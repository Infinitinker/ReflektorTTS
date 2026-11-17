// Windows' structs with every field zero, to be filled in before they are read.

#pragma once

namespace reflektortts {

// A struct with every field zero: for one the caller fills in, or one a Windows call fills in.
template <typename T>
T zeroed() {
    // NOLINTNEXTLINE(bugprone-invalid-enum-default-initialization): callers set enums with no zero value
    return T{};
}

}  // namespace reflektortts
