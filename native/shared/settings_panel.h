// The settings panel, drawn the same in the overlay and in the sidebar: where it is
// drawn, its width, and its contents.

#pragma once

#include "core_state.h"

namespace reflektortts {

// Where the settings panel is drawn, which decides what it shows besides the profile's settings.
enum class SettingsPanelPlace {
    // Over the app being read: whether reading is active or paused, the buttons to pause it and
    // to stop the line, and the last line read.
    Overlay,
    // In the sidebar, for one profile: whether its app is being read.
    Sidebar,
};

// The settings panel's width in the overlay, its window padding included. The sidebar opens wide
// enough to show the contents as wide as there, with room for a scrollbar besides. The desktop app
// knows the sidebar's width too, to choose the side it opens on: change SIDEBAR_WIDTH in
// src/reflektortts/desktop/sidebar/dock.py with it.
inline constexpr float kSettingsPanelWidth = 420.0f;

// The settings panel's contents, in the current ImGui window: a header with the connection state,
// then, while connected, the app and the Input, Processing and Output group boxes (and in the
// overlay, the Last line group box), or why the profile's settings cannot be shown; then the last error with a
// button to dismiss it.
void draw_settings_panel(const CoreState& state, SettingsPanelPlace place);

}  // namespace reflektortts
