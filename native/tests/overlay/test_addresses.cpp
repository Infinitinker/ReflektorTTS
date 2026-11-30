// The overlay's address helpers: displaced's wrap-around, as a jump's displacement computes it, and
// addresses that come back as the pointers they were taken from.

#include <array>
#include <catch2/catch_test_macros.hpp>
#include <cstdint>
#include <limits>

#include "memory/addresses.h"

using reflektortts::address_of;
using reflektortts::displaced;
using reflektortts::pointer_at;

TEST_CASE("displaced adds a negative offset") {
    CHECK(displaced(0x1000, -0x10) == 0xFF0);
    CHECK(displaced(0x1000, 0x10) == 0x1010);
}

TEST_CASE("displaced wraps around as the CPU does") {
    CHECK(displaced(0, -1) == UINTPTR_MAX);
    CHECK(displaced(std::numeric_limits<std::uintptr_t>::max(), 1) == 0);
}

TEST_CASE("An address taken with address_of is the pointer again through pointer_at") {
    std::array<int, 4> values{};

    CHECK(pointer_at<int>(address_of(values.data())) == values.data());
    CHECK(pointer_at<int>(address_of(values.data()) + sizeof(int)) == &values.at(1));
    CHECK(address_of(pointer_at<const int>(address_of(&values.at(2)))) == address_of(&values.at(2)));
}
