pragma Singleton

import QtQuick
import Quickshell
import Quickshell.Io

Singleton {
    id: root
    property var palette: {"primary": "#adc6ff", "surface": "#111318", "surfaceContainer": "#1e1f25", "surfaceText": "#e2e2e9", "surfaceTextVariant": "#c4c6d0", "outline": "#8e9099"}
    readonly property color primary: palette.primary
    readonly property color surface: palette.surface
    readonly property color surfaceContainer: palette.surfaceContainer
    readonly property color surfaceText: palette.surfaceText
    readonly property color surfaceTextVariant: palette.surfaceTextVariant
    readonly property color outline: palette.outline

    FileView {
        id: paletteFile
        path: Quickshell.env("HOME") + "/.config/liquid-shell/matugen.json"
        watchChanges: true
        onFileChanged: reload()
        onLoaded: {
            try {
                const data = JSON.parse(text());
                for (const key of Object.keys(root.palette)) {
                    if (typeof data[key] !== "string" || !/^#([0-9a-fA-F]{6}|[0-9a-fA-F]{8})$/.test(data[key]))
                        throw new Error("Invalid colour: " + key);
                }
                root.palette = data;
            } catch (error) {
                console.warn("Liquid Shell palette:", error);
            }
        }
    }
}
