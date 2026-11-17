// The settings panel's hotkey, and mouse input for ImGui: the app's window procedure is replaced to route its
// messages to the settings panel, which receives them on the thread that draws, and the mouse buttons are
// read directly while the settings panel is open.

#include "input/settings_panel_input.h"

#include <imgui.h>

#include <atomic>
#include <mutex>
#include <unordered_map>
#include <vector>

#include "input/blocking.h"
#include "memory/addresses.h"
#include "memory/functions.h"

extern IMGUI_IMPL_API LRESULT ImGui_ImplWin32_WndProcHandler(HWND window, UINT message, WPARAM wparam, LPARAM lparam);

namespace reflektortts {
namespace {

std::atomic<bool> g_settings_panel_open = false;
bool g_hotkey_down = false;

std::mutex g_windows_mutex;
std::unordered_map<HWND, WNDPROC> g_original_procs;

// Messages arrive on the app's message thread, which in many engines is not the one that
// draws; ImGui may only be used from the drawing thread, so they wait here until its next frame.
struct SettingsPanelMessage {
    HWND window;
    UINT message;
    WPARAM wparam;
    LPARAM lparam;
};
constexpr std::size_t kMaxWaitingMessages = 1024;  // If frames stop, older input is not worth keeping.
std::mutex g_messages_mutex;
std::vector<SettingsPanelMessage> g_waiting_messages;

void deliver_waiting_messages() {
    std::vector<SettingsPanelMessage> messages;
    {
        std::scoped_lock lock(g_messages_mutex);
        messages.swap(g_waiting_messages);
    }
    for (const SettingsPanelMessage& m : messages) {
        ImGui_ImplWin32_WndProcHandler(m.window, m.message, m.wparam, m.lparam);
    }
}

bool is_down(int key) {
    // The state's top bit says the key is down, which makes the SHORT negative.
    return GetAsyncKeyState(key) < 0;
}

LRESULT CALLBACK overlay_window_proc(HWND window, UINT message, WPARAM wparam, LPARAM lparam) {
    WNDPROC original = nullptr;
    {
        std::scoped_lock lock(g_windows_mutex);
        original = g_original_procs[window];
    }
    // Input messages queued for the app are already taken off the queue by the message hooks;
    // this catches the ones sent straight to the window.
    if (g_settings_panel_open) {
        send_to_settings_panel(window, message, wparam, lparam);
        if (app_input_blocked() && is_blocked_message(message)) {
            return 0;
        }
    }
    return CallWindowProcW(original, window, message, wparam, lparam);
}

// Apps using DirectInput, or replacing their window procedure, keep click messages from
// reaching ImGui; reading the buttons directly works regardless. ImGui ignores repeated
// states, so clicks that do arrive as messages are not counted twice.
void poll_mouse_buttons() {
    bool swapped = GetSystemMetrics(SM_SWAPBUTTON) != 0;
    ImGuiIO& io = ImGui::GetIO();
    io.AddMouseButtonEvent(ImGuiMouseButton_Left, is_down(swapped ? VK_RBUTTON : VK_LBUTTON));
    io.AddMouseButtonEvent(ImGuiMouseButton_Right, is_down(swapped ? VK_LBUTTON : VK_RBUTTON));
}

}  // namespace

void attach_input(HWND window) {
    std::scoped_lock lock(g_windows_mutex);
    if (window == nullptr || g_original_procs.contains(window)) {
        return;
    }
    // Register the original first: the new procedure may run as soon as it is set.
    // Windows keeps a window's procedure as a LONG_PTR.
    auto original = static_cast<std::uintptr_t>(GetWindowLongPtrW(window, GWLP_WNDPROC));
    g_original_procs[window] = function_at<WNDPROC>(pointer_at<void>(original));
    SetWindowLongPtrW(window, GWLP_WNDPROC, static_cast<LONG_PTR>(address_of(code_address(&overlay_window_proc))));
}

bool update_settings_panel_toggle(HWND window) {
    bool foreground = GetForegroundWindow() == window;
    bool down = foreground && is_down(VK_CONTROL) && is_down(VK_SHIFT) && is_down('R');
    if (down && !g_hotkey_down) {
        g_settings_panel_open = !g_settings_panel_open;
        block_app_input(g_settings_panel_open);
        ImGuiIO& io = ImGui::GetIO();
        // Apps often hide the system cursor, so ImGui draws its own while the settings panel is open.
        io.MouseDrawCursor = g_settings_panel_open;
    }
    g_hotkey_down = down;
    deliver_waiting_messages();
    if (g_settings_panel_open && foreground) {
        poll_mouse_buttons();
    }
    return g_settings_panel_open;
}

bool settings_panel_open() {
    return g_settings_panel_open;
}

bool is_app_window(HWND window) {
    std::scoped_lock lock(g_windows_mutex);
    return g_original_procs.contains(window);
}

// The settings panel is used with the mouse only: keys pressed for other overlays (or sent by them) while
// it is open would otherwise press its controls.
void send_to_settings_panel(HWND window, UINT message, WPARAM wparam, LPARAM lparam) {
    if (!g_settings_panel_open || (message >= WM_KEYFIRST && message <= WM_KEYLAST)) {
        return;
    }
    std::scoped_lock lock(g_messages_mutex);
    if (g_waiting_messages.size() < kMaxWaitingMessages) {
        g_waiting_messages.push_back({.window = window, .message = message, .wparam = wparam, .lparam = lparam});
    }
}

}  // namespace reflektortts
