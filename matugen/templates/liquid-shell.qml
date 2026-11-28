
pragma Singleton

import QtQuick

QtObject {
    readonly property color primary: "{{colors.primary.default.hex}}"
    readonly property color surface: "{{colors.surface.default.hex}}"
    readonly property color surfaceContainer: "{{colors.surface_container.default.hex}}"
    readonly property color surfaceText: "{{colors.on_surface.default.hex}}"
    readonly property color surfaceTextVariant: "{{colors.on_surface_variant.default.hex}}"
    readonly property color outline: "{{colors.outline.default.hex}}"
}

