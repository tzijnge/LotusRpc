
#pragma once

#include <array>
#include <cstddef>

#include <etl/optional.h>
#include <etl/expected.h>
#include <etl/span.h>
#include <etl/string_view.h>

namespace lrpc
{
    using string_view = etl::string_view;

    template <typename T>
    using span = etl::span<T>;

    template <typename T, size_t N>
    using array = std::array<T, N>;

    template <typename T>
    using optional = etl::optional<T>;

    template <typename T, typename E>
    using expected = etl::expected<T, E>;
}
