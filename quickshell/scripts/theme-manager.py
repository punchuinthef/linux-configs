#!/usr/bin/env python3
import os
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image
import shutil
import subprocess
import tempfile
import re

CACHE_DIR = Path.home() / '.cache/liquid-shell/palettes'
CONFIG_DIR = Path.home() / '.config/liquid-shell'
PREFERENCES_FILE = CONFIG_DIR / 'wallpaper-themes.json'
PROJECT_DIR = Path(__file__).resolve().parent.parent
ACTIVE_PALETTE = CONFIG_DIR / 'matugen.json'
MATUGEN_TEMPLATE = Path.home() / '.config/matugen/templates/liquid-shell.qml'
YALMP_TEMPLATE = Path.home() / '.config/matugen/templates/yalmp.json'
YALMP_PALETTE = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config') / 'yalmp/config/matugen.json'
REQUIRED_COLORS = ('primary', 'surface', 'surfaceContainer', 'surfaceText', 'surfaceTextVariant', 'outline')
JSON_COLORS = ('background', 'surface', 'surface_container', 'surface_variant', 'on_surface', 'on_surface_variant', 'primary', 'on_primary', 'primary_container', 'on_primary_container', 'outline', 'error')
VALID_MODES = {'auto', 'light', 'dark'}


def wallpaper_hash(path):
    digest = hashlib.sha256()
    with path.open('rb') as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def detect_theme(wallpaper):
    with Image.open(wallpaper) as image:
        image = image.convert('RGB')
        image.thumbnail((100, 100))
        pixels = list(image.get_flattened_data() if hasattr(image, 'get_flattened_data') else image.getdata())
        brightness = sum(.2126*r + .7152*g + .0722*b for r,g,b in pixels) / len(pixels)
    return 'light' if brightness >= 128 else 'dark'


def load_preferences():
    return json.loads(PREFERENCES_FILE.read_text(encoding='utf-8')) if PREFERENCES_FILE.exists() else {}


def save_preferences(preferences):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    PREFERENCES_FILE.write_text(json.dumps(preferences, indent=4), encoding='utf-8')


def get_mode(wallpaper):
    return load_preferences().get(wallpaper_hash(wallpaper), 'auto')


def resolve_mode(wallpaper):
    mode = get_mode(wallpaper)
    return detect_theme(wallpaper) if mode == 'auto' else mode


def palette_path(wallpaper, mode):
    return CACHE_DIR / f'{wallpaper_hash(wallpaper)}-{mode}.qml'


def read_palette(path):
    content = path.read_text(encoding='utf-8')
    if 'pragma Singleton' not in content:
        raise RuntimeError('Generated palette is missing its singleton declaration.')
    data = {}
    for color in REQUIRED_COLORS:
        match = re.search(r'\breadonly\s+property\s+color\s+' + re.escape(color) + r'\s*:\s*"(#[0-9a-fA-F]{6}(?:[0-9a-fA-F]{2})?)"', content)
        if not match:
            raise RuntimeError(f'Invalid or missing QML color: {color}')
        data[color] = match.group(1)
    return data


def validate_palette(path):
    read_palette(path)


def validate_json(path):
    data = json.loads(path.read_text(encoding='utf-8'))
    for key in JSON_COLORS:
        if not isinstance(data.get(key), str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', data[key]):
            raise RuntimeError(f'Invalid or missing YALMP color: {key}')


def valid(path, validator):
    try:
        validator(path)
        return True
    except (OSError, ValueError, RuntimeError, AttributeError):
        return False


def atomic_apply(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() and source.read_bytes() == destination.read_bytes():
        return
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(mode='wb', dir=destination.parent, prefix='.matugen-', suffix=destination.suffix, delete=False) as temporary:
            temporary_path = Path(temporary.name)
            with source.open('rb') as palette:
                shutil.copyfileobj(palette, temporary)
            temporary.flush()
            os.fsync(temporary.fileno())
        os.replace(temporary_path, destination)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def generate_palette(wallpaper, mode):
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cached = palette_path(wallpaper, mode)
    # Separate paired cache: legacy QML-only entries remain usable without YALMP.
    enabled = YALMP_TEMPLATE.is_file()
    if enabled:
        fingerprint = hashlib.sha256(MATUGEN_TEMPLATE.read_bytes() + b'\0' + YALMP_TEMPLATE.read_bytes()).hexdigest()[:20]
        cached = cached.with_name(f'{cached.stem}-paired-{fingerprint}.qml')
    cached_json = cached.with_suffix('.json') if enabled else None
    if valid(cached, validate_palette) and (not enabled or valid(cached_json, validate_json)):
        print('Using cached palette(s).')
        return cached, cached_json
    if shutil.which('matugen') is None:
        raise RuntimeError('Matugen is not installed.')
    if not MATUGEN_TEMPLATE.is_file():
        raise RuntimeError(f'Matugen template not found: {MATUGEN_TEMPLATE}')
    print(f'Generating {mode} palette(s) with Matugen...')
    with tempfile.TemporaryDirectory(prefix='liquid-shell-') as directory:
        temporary_dir = Path(directory)
        generated = temporary_dir / 'MatugenColors.qml'
        generated_json = temporary_dir / 'matugen.json'
        config = temporary_dir / 'config.toml'
        # JSON quoted strings are suitable TOML basic strings for these paths.
        def template(name, source, output):
            return f'\n[templates.{name}]\ninput_path = {json.dumps(str(source), ensure_ascii=False)}\noutput_path = {json.dumps(str(output), ensure_ascii=False)}\n'
        base = '[config]\nreload_apps = false\n' + template('liquid_shell', MATUGEN_TEMPLATE, generated)
        def run(include_json):
            generated.unlink(missing_ok=True)
            generated_json.unlink(missing_ok=True)
            config.write_text(base + (template('yalmp', YALMP_TEMPLATE, generated_json) if include_json else ''), encoding='utf-8')
            subprocess.run(['matugen', '--config', str(config), 'image', str(wallpaper), '--mode', mode, '--source-color-index', '0'], check=True)
            validate_palette(generated)
            if include_json:
                validate_json(generated_json)
        try:
            run(enabled)
        except (OSError, ValueError, RuntimeError, AttributeError, subprocess.CalledProcessError) as error:
            if not enabled:
                raise
            print(f'Warning: paired palette generation failed: {error}; trying Liquid Shell only.')
            run(False)
            cached = palette_path(wallpaper, mode)
            cached_json = None
        if cached_json is not None:
            atomic_apply(generated_json, cached_json)
        atomic_apply(generated, cached)
    return cached, cached_json


def apply_palette(wallpaper):
    mode = resolve_mode(wallpaper)
    cached, cached_json = generate_palette(wallpaper, mode)
    validate_palette(cached)
    with tempfile.TemporaryDirectory(prefix='liquid-shell-active-') as directory:
        source = Path(directory) / 'matugen.json'
        source.write_text(json.dumps(read_palette(cached), indent=2) + '\n', encoding='utf-8')
        atomic_apply(source, ACTIVE_PALETTE)
    print(f'Applied {mode} Liquid Shell palette.')
    if cached_json is not None:
        try:
            validate_json(cached_json)
            atomic_apply(cached_json, YALMP_PALETTE)
            print(f'Applied YALMP palette: {YALMP_PALETTE}')
        except (OSError, ValueError, RuntimeError, AttributeError) as error:
            print(f'Warning: YALMP palette could not be applied: {error}')


def set_mode(wallpaper, mode):
    if mode not in VALID_MODES:
        raise ValueError(f'Invalid mode: {mode}')
    preferences = load_preferences()
    preferences[wallpaper_hash(wallpaper)] = mode
    save_preferences(preferences)


def main():
    parser = argparse.ArgumentParser(description='Liquid Shell wallpaper theme manager')
    parser.add_argument('wallpaper', type=Path)
    parser.add_argument('--mode', choices=sorted(VALID_MODES))
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    wallpaper = args.wallpaper.expanduser().resolve()
    if not wallpaper.is_file():
        parser.error(f'Wallpaper not found: {wallpaper}')
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    if args.mode:
        set_mode(wallpaper, args.mode)
        print(f'Saved theme mode: {args.mode}')
    print(f'Wallpaper: {wallpaper.name}')
    print(f'SHA-256: {wallpaper_hash(wallpaper)}')
    print(f'Theme preference: {get_mode(wallpaper)}')
    print(f'Resolved theme: {resolve_mode(wallpaper)}')
    if args.apply:
        apply_palette(wallpaper)


if __name__ == '__main__':
    main()
