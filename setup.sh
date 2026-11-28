#!/bin/bash
set -euo pipefail

# Declaring the necessary packages
pacman_packages=(
	linux-headers
	playerctl
	discord
	dolphin
	dunst
	fish
	haruna
	hyprcursor
	hypridle
	hyprland
	hyprlock
	kitty
	neovim
	nvidia-open
	nvidia-utils
	pipewire-alsa
	pipewire-audio
	pipewire-pulse
	sddm
	slurp
	wl-clipboard
	swappy
	wireplumber
	hyprpolkitagent
	hyprland-guiutils
	hyprland-qt-support
	hyprlang
	kid3
	audacity
	nwg-look
	qt5ct
	qt6ct
	matugen
	quickshell
	cava
	fastfetch
	
		)

sudo pacman -Syu --needed "${pacman_packages[@]}"
