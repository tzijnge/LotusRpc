// IWYU pragma: no_include <variant>
// IWYU pragma: no_include "MetaError.hpp"
#include <cstdint> // IWYU pragma: keep
#include <string>
#include <tuple> // IWYU pragma: keep

#include <gmock/gmock.h>
#include <gtest/gtest.h>

#include "TestUtils.hpp"
#include "generated/Server6/Server6.hpp"

using ::testing::ElementsAre;
using ::testing::Return;

class MockServer6Srv0 : public srv6::srv0_shim
{
public:
    MOCK_METHOD(uint8_t, state, (), (override));
    MOCK_METHOD(void, button, (uint8_t), (override));
    MOCK_METHOD(void, values, (lrpc::span<const uint8_t>), (override));
    MOCK_METHOD((std::tuple<uint8_t, uint8_t>), a_b, (), (override));
    MOCK_METHOD(uint8_t, members, (uint8_t, uint8_t), (override));
    MOCK_METHOD(void, sample, (uint8_t), (override));
};

using TestServer6 = testutils::TestServerBase<srv6::Server6, MockServer6Srv0>;

TEST_F(TestServer6, returnWithSameNameAsFunction)
{
    EXPECT_CALL(service, state()).WillOnce(Return(0xAB));
    EXPECT_EQ("030000AB", receive("020000"));
}

TEST_F(TestServer6, paramWithSameNameAsFunction)
{
    EXPECT_CALL(service, button(0xCD));
    EXPECT_EQ("020001", receive("030001CD"));
}

TEST_F(TestServer6, arrayParamWithSameNameAsFunction)
{
    EXPECT_CALL(service, values(ElementsAre(0x11, 0x22)));
    EXPECT_EQ("020002", receive("0400021122"));
}

TEST_F(TestServer6, compositeReturnWithSameNameAsFunction)
{
    EXPECT_CALL(service, a_b()).WillOnce(Return(std::tuple<uint8_t, uint8_t>{uint8_t{0x11}, uint8_t{0x22}}));
    EXPECT_EQ("0400031122", receive("020003"));
}

TEST_F(TestServer6, paramAndReturnWithSameNameAsServiceMember)
{
    EXPECT_CALL(service, members(0x11, 0x22)).WillOnce(Return(0x33));
    EXPECT_EQ("03000433", receive("0400041122"));
}

TEST_F(TestServer6, paramWithSameNameAsClientStream)
{
    EXPECT_CALL(service, sample(0xEF));
    EXPECT_EQ("", receive("030005EF"));
}
