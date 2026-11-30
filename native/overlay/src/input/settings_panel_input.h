// The settings panel's hotkey, and the window messages and mouse input that reach the settings panel (ImGui) instead
// of the app while it is open.

#pragma once

#include <windows.h>

namespace reflektortts {

// Routes the window's mouse messages to ImGui while the settings panel is open, and keeps mouse and
// keyboard messages from the app. Safe to call again for the same or a new window.
void attach_input(HWND window);

// Checks the Ctrl+Shift+R hotkey (only while the app window is in front), hands the settings panel the
// window messages sent to it since the last frame, reads the mouse buttons while the settings panel is
// open, and returns whether the settings panel is open. Call once per frame, before ImGui::NewFrame, on
// the thread that draws.
bool update_settings_panel_toggle(HWND window);

bool settings_panel_open();

// Whether attach_input was called for the window: one the app draws to and the settings panel is shown on.
bool is_app_window(HWND window);

// Hands a window message to the settings panel (ImGui), e.g. one taken from the app's message queue;
// keyboard messages are dropped, since the settings panel is used with the mouse only. Safe from any
// thread: the settings panel receives it at the start of its next frame.
void send_to_settings_panel(HWND window, UINT message, WPARAM wparam, LPARAM lparam);

}  // namespace reflektortts
