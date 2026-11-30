# The C++ tests, one program that ctest runs. They may include from every part of the native code,
# and compile the files they test with them.
FetchContent_MakeAvailable(Catch2)
# Catch2's headers are included as system headers, which compilers do not warn about.
get_target_property(catch2_includes Catch2 INTERFACE_INCLUDE_DIRECTORIES)
set_property(TARGET Catch2 APPEND PROPERTY INTERFACE_SYSTEM_INCLUDE_DIRECTORIES ${catch2_includes})

add_executable(reflektortts-tests
    sidebar/test_arguments.cpp
    ${PROJECT_SOURCE_DIR}/sidebar/src/arguments.cpp)
target_include_directories(reflektortts-tests PRIVATE ${PROJECT_SOURCE_DIR}/sidebar/src ${PROJECT_SOURCE_DIR}/shared)
if(WIN32)
    # addresses.h includes windows.h.
    target_sources(reflektortts-tests PRIVATE overlay/test_addresses.cpp)
    target_include_directories(reflektortts-tests PRIVATE ${PROJECT_SOURCE_DIR}/overlay/src)
endif()
target_link_libraries(reflektortts-tests PRIVATE Catch2::Catch2WithMain reflektortts-warnings)
if(MINGW)
    # Like the programs it tests: it runs without the MinGW runtime DLLs on the PATH.
    target_link_options(reflektortts-tests PRIVATE -static)
endif()

# Each test case is a test of its own for ctest, found by running the program after it is built.
list(APPEND CMAKE_MODULE_PATH ${catch2_SOURCE_DIR}/extras)
include(Catch)
catch_discover_tests(reflektortts-tests)
