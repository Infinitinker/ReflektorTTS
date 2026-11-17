// The ImGui window filling the SDL window, which draws the settings panel as it is shown in a
// window of its own, and the SDL window's title.

#include "sidebar_ui.h"

#include <imgui.h>

#include <format>

#include "settings_panel.h"
#include "widgets.h"

namespace reflektortts {

void draw_sidebar_ui(const CoreState& state) {
    const ImGuiViewport* viewport = ImGui::GetMainViewport();
    ImGui::SetNextWindowPos(viewport->WorkPos);
    ImGui::SetNextWindowSize(viewport->WorkSize);
    // The SDL window has the frame, so this one has neither rounded corners nor a border.
    ImGui::PushStyleVar(ImGuiStyleVar_WindowRounding, 0.0f);
    ImGui::PushStyleVar(ImGuiStyleVar_WindowBorderSize, 0.0f);
    ImGui::Begin("##settings", nullptr,
                 combined_flags(ImGuiWindowFlags_NoTitleBar, ImGuiWindowFlags_NoResize, ImGuiWindowFlags_NoMove,
                                ImGuiWindowFlags_NoCollapse, ImGuiWindowFlags_NoSavedSettings,
                                ImGuiWindowFlags_NoBringToFrontOnFocus));
    ImGui::PopStyleVar(2);
    draw_settings_panel(state, SettingsPanelPlace::Sidebar);
    ImGui::End();
}

std::string window_title(const CoreState& state) {
    return state.app.empty() ? "Profile settings – ReflektorTTS"
                             : std::format("{} – Profile settings – ReflektorTTS", state.app);
}

}  // namespace reflektortts
