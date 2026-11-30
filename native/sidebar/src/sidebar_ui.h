// What the sidebar shows: the ImGui window with the settings panel, filling the SDL window,
// and the SDL window's title.

#pragma once

#include <string>

#include "core_state.h"

namespace reflektortts {

// The settings panel in one ImGui window that fills the SDL window, with no title bar of its own.
void draw_sidebar_ui(const CoreState& state);

// The SDL window's title: "<app title> – Profile settings – ReflektorTTS", or "Profile settings –
// ReflektorTTS" while the app is not known.
std::string window_title(const CoreState& state);

}  // namespace reflektortts
