// The sidebar's command line: what parse_arguments reads from it, and the ArgumentError it throws for
// each way it can be wrong.

#include <catch2/catch_test_macros.hpp>
#include <catch2/matchers/catch_matchers_string.hpp>
#include <initializer_list>
#include <string>
#include <string_view>
#include <vector>

#include "arguments.h"
#include "transport.h"

using Catch::Matchers::ContainsSubstring;
using reflektortts::ArgumentError;
using reflektortts::Dock;
using reflektortts::DockSide;
using reflektortts::kDefaultCorePort;
using reflektortts::parse_arguments;
using reflektortts::SidebarArguments;

namespace {

// The arguments after the program's name, as main() gets them.
SidebarArguments parse(std::initializer_list<std::string_view> words) {
    std::vector<std::string> strings(words.begin(), words.end());
    std::vector<char*> arguments;
    arguments.reserve(strings.size());
    for (std::string& argument : strings) {
        arguments.push_back(argument.data());
    }
    return parse_arguments(arguments);
}

// The message of the ArgumentError the arguments throw, or "no error".
std::string error_of(std::initializer_list<std::string_view> words) {
    try {
        parse(words);
    } catch (const ArgumentError& error) {
        return error.what();
    }
    return "no error";
}

// The dock the arguments give; the test stops there if they give none.
Dock dock_of(const SidebarArguments& arguments) {
    REQUIRE(arguments.dock.has_value());
    return arguments.dock.value_or(Dock{});
}

}  // namespace

TEST_CASE("A profile alone gets the default port and no dock") {
    const SidebarArguments arguments = parse({"--profile", "gta2"});

    CHECK(arguments.profile == "gta2");
    CHECK(arguments.port == kDefaultCorePort);
    CHECK_FALSE(arguments.dock.has_value());
}

TEST_CASE("The port is read") {
    CHECK(parse({"--port", "47822", "--profile", "gta2"}).port == 47822);
}

TEST_CASE("All four dock arguments say where the sidebar opens, on the right") {
    const SidebarArguments arguments = parse(
        {"--profile", "gta2", "--dock-side", "right", "--dock-x", "1200", "--dock-y", "-8", "--dock-height", "900"});

    const Dock dock = dock_of(arguments);
    CHECK(dock.side == DockSide::Right);
    CHECK(dock.x == 1200);
    CHECK(dock.y == -8);
    CHECK(dock.height == 900);
}

TEST_CASE("All four dock arguments say where the sidebar opens, on the left") {
    const SidebarArguments arguments = parse(
        {"--dock-height", "700", "--dock-y", "40", "--dock-x", "300", "--dock-side", "left", "--profile", "gta2"});

    const Dock dock = dock_of(arguments);
    CHECK(dock.side == DockSide::Left);
    CHECK(dock.x == 300);
    CHECK(dock.y == 40);
    CHECK(dock.height == 700);
}

TEST_CASE("No profile is an error that says how to start the sidebar") {
    const std::string error = error_of({"--port", "47822"});

    CHECK_THAT(error, ContainsSubstring("No profile given"));
    CHECK_THAT(error, ContainsSubstring("Start it as: reflektortts-sidebar --profile <id>"));
}

TEST_CASE("An unknown argument is an error") {
    CHECK_THAT(error_of({"--profile", "gta2", "--size", "2"}), ContainsSubstring("Unknown argument \"--size\"."));
}

TEST_CASE("An argument given twice is an error") {
    CHECK_THAT(error_of({"--profile", "gta2", "--profile", "vlc"}), ContainsSubstring("--profile is given twice."));
}

TEST_CASE("Nothing after an argument's name is an error") {
    CHECK_THAT(error_of({"--profile", "gta2", "--port"}), ContainsSubstring("Nothing given after --port."));
    CHECK_THAT(error_of({"--profile", ""}), ContainsSubstring("Nothing given after --profile."));
}

TEST_CASE("A port out of range is an error") {
    CHECK_THAT(error_of({"--profile", "gta2", "--port", "0"}), ContainsSubstring("must be from 1 to 65535"));
    CHECK_THAT(error_of({"--profile", "gta2", "--port", "65536"}), ContainsSubstring("must be from 1 to 65535"));
}

TEST_CASE("A port that is not a whole number is an error") {
    CHECK_THAT(error_of({"--profile", "gta2", "--port", "47a"}),
               ContainsSubstring("\"47a\" after --port is not a whole number."));
    CHECK_THAT(error_of({"--profile", "gta2", "--port", "4.5"}), ContainsSubstring("is not a whole number."));
}

TEST_CASE("Three of the four dock arguments are an error") {
    CHECK_THAT(error_of({"--profile", "gta2", "--dock-side", "right", "--dock-x", "0", "--dock-y", "0"}),
               ContainsSubstring("The dock arguments go together"));
}

TEST_CASE("A dock side other than right or left is an error") {
    CHECK_THAT(
        error_of({"--profile", "gta2", "--dock-side", "up", "--dock-x", "0", "--dock-y", "0", "--dock-height", "900"}),
        ContainsSubstring("\"up\" after --dock-side is neither right nor left."));
}

TEST_CASE("A dock height of 0 is an error") {
    CHECK_THAT(
        error_of({"--profile", "gta2", "--dock-side", "left", "--dock-x", "0", "--dock-y", "0", "--dock-height", "0"}),
        ContainsSubstring("The height after --dock-height must be more than 0."));
}
