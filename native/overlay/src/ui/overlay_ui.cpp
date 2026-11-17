// The hint shown for the first seconds, and the ImGui window around the settings panel, drawn
// while the settings panel is open, over the subtitles.

#include "ui/overlay_ui.h"

#include <imgui.h>

#include <cfloat>

#include "api_client.h"
#include "input/settings_panel_input.h"
#include "settings_panel.h"
#include "ui/subtitles.h"
#include "widgets.h"

namespace reflektortts {
namespace {

constexpr double kHintSeconds = 10.0;

void draw_hint() {
    ImGui::SetNextWindowPos(ImVec2(10.0f, 10.0f));
    ImGui::SetNextWindowBgAlpha(0.6f);
    ImGui::Begin(
        "##hint", nullptr,
        combined_flags(ImGuiWindowFlags_NoDecoration, ImGuiWindowFlags_NoInputs, ImGuiWindowFlags_AlwaysAutoResize,
                       ImGuiWindowFlags_NoSavedSettings, ImGuiWindowFlags_NoFocusOnAppearing, ImGuiWindowFlags_NoNav));
    ImGui::TextUnformatted("ReflektorTTS: Ctrl+Shift+R opens the settings panel.");
    ImGui::End();
}

void draw_settings_panel_window(const CoreState& state) {
    ImGui::SetNextWindowPos(ImVec2(20.0f, 20.0f), ImGuiCond_FirstUseEver);
    ImGui::SetNextWindowSizeConstraints(ImVec2(kSettingsPanelWidth, 0.0f), ImVec2(kSettingsPanelWidth, FLT_MAX));
    ImGui::Begin("ReflektorTTS", nullptr,
                 combined_flags(ImGuiWindowFlags_NoTitleBar, ImGuiWindowFlags_NoCollapse,
                                ImGuiWindowFlags_NoSavedSettings, ImGuiWindowFlags_AlwaysAutoResize));
    draw_settings_panel(state, SettingsPanelPlace::Overlay);
    disabled_text("Ctrl+Shift+R closes the settings panel.");
    ImGui::End();
}

}  // namespace

void draw_ui() {
    CoreState state = core_state();
    draw_subtitle(state);
    if (settings_panel_open()) {
        draw_settings_panel_window(state);
    } else if (ImGui::GetTime() < kHintSeconds) {
        draw_hint();
    }
}

}  // namespace reflektortts
