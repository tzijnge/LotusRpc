from io import StringIO

from lrpc.codegen.cppfile import CppFile
from lrpc.codegen.struct_codec_writer import StructCodecWriter
from lrpc.core import LrpcStruct, LrpcStructDict


def assert_encoder(struct: LrpcStructDict, expected: str, namespace: str | None = None) -> None:
    mock_file = StringIO()
    writer = StructCodecWriter(CppFile.from_writer(mock_file.write), LrpcStruct(struct), namespace)
    writer.write_encoder()

    assert mock_file.getvalue() == expected


def assert_decoder(struct: LrpcStructDict, expected: str, namespace: str | None = None) -> None:
    mock_file = StringIO()
    writer = StructCodecWriter(CppFile.from_writer(mock_file.write), LrpcStruct(struct), namespace)
    writer.write_decoder()

    assert mock_file.getvalue() == expected


def test_encoder_single_field_intrinsic() -> None:
    func: LrpcStructDict = {
        "name": "test_struct",
        "fields": [
            {"name": "f1", "type": "uint8_t"},
        ],
    }
    expected = """template<>
inline void write_unchecked<test_struct>(etl::byte_stream_writer& _lrpc_writer, const test_struct& value)
{
    lrpc::write_unchecked<uint8_t>(_lrpc_writer, value.f1);
}
"""

    assert_encoder(func, expected)


def test_encoder_single_field_auto_string() -> None:
    func: LrpcStructDict = {
        "name": "test_struct",
        "fields": [
            {"name": "f1", "type": "string"},
        ],
    }
    expected = """template<>
inline void write_unchecked<test_struct>(etl::byte_stream_writer& _lrpc_writer, const test_struct& value)
{
    lrpc::write_unchecked<lrpc::tags::string_auto>(_lrpc_writer, value.f1);
}
"""

    assert_encoder(func, expected)


def test_encoder_single_field_fixed_size_string() -> None:
    func: LrpcStructDict = {
        "name": "test_struct",
        "fields": [
            {"name": "f1", "type": "string_2"},
        ],
    }
    expected = """template<>
inline void write_unchecked<test_struct>(etl::byte_stream_writer& _lrpc_writer, const test_struct& value)
{
    lrpc::write_unchecked<lrpc::tags::string_n>(_lrpc_writer, value.f1, 2);
}
"""

    assert_encoder(func, expected)


def test_encoder_single_field_array() -> None:
    func: LrpcStructDict = {
        "name": "test_struct",
        "fields": [
            {"name": "f1", "type": "uint8_t", "count": 2},
        ],
    }
    expected = """template<>
inline void write_unchecked<test_struct>(etl::byte_stream_writer& _lrpc_writer, const test_struct& value)
{
    lrpc::write_unchecked<lrpc::tags::array_n<uint8_t>>(_lrpc_writer, value.f1, 2);
}
"""

    assert_encoder(func, expected)


def test_encoder_single_field_array_of_fixed_size_string() -> None:
    func: LrpcStructDict = {
        "name": "test_struct",
        "fields": [
            {"name": "f1", "type": "string_3", "count": 2},
        ],
    }
    expected = """template<>
inline void write_unchecked<test_struct>(etl::byte_stream_writer& _lrpc_writer, const test_struct& value)
{
    lrpc::write_unchecked<lrpc::tags::array_n<lrpc::tags::string_n>>(_lrpc_writer, value.f1, 2, 3);
}
"""

    assert_encoder(func, expected)


def test_encoder_single_field_custom_no_namespace() -> None:
    func: LrpcStructDict = {
        "name": "test_struct",
        "fields": [
            {"name": "f1", "type": "@MyType"},
        ],
    }
    expected = """template<>
inline void write_unchecked<test_struct>(etl::byte_stream_writer& _lrpc_writer, const test_struct& value)
{
    lrpc::write_unchecked<MyType>(_lrpc_writer, value.f1);
}
"""

    assert_encoder(func, expected)


def test_encoder_single_field_custom_in_namespace() -> None:
    func: LrpcStructDict = {
        "name": "test_struct",
        "fields": [
            {"name": "f1", "type": "@MyType"},
        ],
    }
    expected = """template<>
inline void write_unchecked<ns1::test_struct>(etl::byte_stream_writer& _lrpc_writer, const ns1::test_struct& value)
{
    lrpc::write_unchecked<ns1::MyType>(_lrpc_writer, value.f1);
}
"""

    assert_encoder(func, expected, "ns1")


def test_encoder_single_field_array_of_custom_in_namespace() -> None:
    func: LrpcStructDict = {
        "name": "test_struct",
        "fields": [
            {"name": "f1", "type": "@MyType", "count": 2},
        ],
    }
    expected = """template<>
inline void write_unchecked<ns1::test_struct>(etl::byte_stream_writer& _lrpc_writer, const ns1::test_struct& value)
{
    lrpc::write_unchecked<lrpc::tags::array_n<ns1::MyType>>(_lrpc_writer, value.f1, 2);
}
"""

    assert_encoder(func, expected, "ns1")


def test_encoder_single_field_optional_of_custom_no_namespace() -> None:
    func: LrpcStructDict = {
        "name": "test_struct",
        "fields": [
            {"name": "f1", "type": "@MyType", "count": "?"},
        ],
    }
    expected = """template<>
inline void write_unchecked<test_struct>(etl::byte_stream_writer& _lrpc_writer, const test_struct& value)
{
    lrpc::write_unchecked<lrpc::optional<MyType>>(_lrpc_writer, value.f1);
}
"""

    assert_encoder(func, expected)


def test_encoder_single_field_optional_of_custom_in_namespace() -> None:
    func: LrpcStructDict = {
        "name": "test_struct",
        "fields": [
            {"name": "f1", "type": "@MyType", "count": "?"},
        ],
    }
    expected = """template<>
inline void write_unchecked<ns1::test_struct>(etl::byte_stream_writer& _lrpc_writer, const ns1::test_struct& value)
{
    lrpc::write_unchecked<lrpc::optional<ns1::MyType>>(_lrpc_writer, value.f1);
}
"""

    assert_encoder(func, expected, "ns1")


def test_encoder_three_fields() -> None:
    func: LrpcStructDict = {
        "name": "test_struct",
        "fields": [
            {"name": "f1", "type": "@MyType", "count": "?"},
            {"name": "f2", "type": "string_2", "count": 3},
            {"name": "f3", "type": "bool"},
        ],
    }
    expected = """template<>
inline void write_unchecked<ns1::test_struct>(etl::byte_stream_writer& _lrpc_writer, const ns1::test_struct& value)
{
    lrpc::write_unchecked<lrpc::optional<ns1::MyType>>(_lrpc_writer, value.f1);
    lrpc::write_unchecked<lrpc::tags::array_n<lrpc::tags::string_n>>(_lrpc_writer, value.f2, 3, 2);
    lrpc::write_unchecked<bool>(_lrpc_writer, value.f3);
}
"""

    assert_encoder(func, expected, "ns1")


def test_decoder_single_field_intrinsic() -> None:
    func: LrpcStructDict = {
        "name": "test_struct",
        "fields": [
            {"name": "f1", "type": "uint8_t"},
        ],
    }
    expected = """template<>
inline test_struct read_unchecked<test_struct>(etl::byte_stream_reader& reader)
{
    test_struct value {};
    value.f1 = lrpc::read_unchecked<uint8_t>(reader);
    return value;
}
"""

    assert_decoder(func, expected)


def test_decoder_single_field_auto_string() -> None:
    func: LrpcStructDict = {
        "name": "test_struct",
        "fields": [
            {"name": "f1", "type": "string"},
        ],
    }
    expected = """template<>
inline test_struct read_unchecked<test_struct>(etl::byte_stream_reader& reader)
{
    test_struct value {};
    value.f1 = lrpc::read_unchecked<lrpc::tags::string_auto>(reader);
    return value;
}
"""

    assert_decoder(func, expected)


def test_decoder_single_field_fixed_size_string() -> None:
    func: LrpcStructDict = {
        "name": "test_struct",
        "fields": [
            {"name": "f1", "type": "string_2"},
        ],
    }
    expected = """template<>
inline test_struct read_unchecked<test_struct>(etl::byte_stream_reader& reader)
{
    test_struct value {};
    value.f1 = lrpc::read_unchecked<lrpc::tags::string_n>(reader, 2);
    return value;
}
"""

    assert_decoder(func, expected)


def test_decoder_single_field_array() -> None:
    func: LrpcStructDict = {
        "name": "test_struct",
        "fields": [
            {"name": "f1", "type": "uint8_t", "count": 2},
        ],
    }
    expected = """template<>
inline test_struct read_unchecked<test_struct>(etl::byte_stream_reader& reader)
{
    test_struct value {};
    lrpc::read_unchecked<lrpc::tags::array_n<uint8_t>>(reader, value.f1, 2);
    return value;
}
"""

    assert_decoder(func, expected)


def test_decoder_single_field_array_of_fixed_size_string() -> None:
    func: LrpcStructDict = {
        "name": "test_struct",
        "fields": [
            {"name": "f1", "type": "string_3", "count": 2},
        ],
    }
    expected = """template<>
inline test_struct read_unchecked<test_struct>(etl::byte_stream_reader& reader)
{
    test_struct value {};
    lrpc::read_unchecked<lrpc::tags::array_n<lrpc::tags::string_n>>(reader, value.f1, 2, 3);
    return value;
}
"""

    assert_decoder(func, expected)


def test_decoder_single_field_custom_no_namespace() -> None:
    func: LrpcStructDict = {
        "name": "test_struct",
        "fields": [
            {"name": "f1", "type": "@MyType"},
        ],
    }
    expected = """template<>
inline test_struct read_unchecked<test_struct>(etl::byte_stream_reader& reader)
{
    test_struct value {};
    value.f1 = lrpc::read_unchecked<MyType>(reader);
    return value;
}
"""

    assert_decoder(func, expected)


def test_decoder_single_field_custom_in_namespace() -> None:
    func: LrpcStructDict = {
        "name": "test_struct",
        "fields": [
            {"name": "f1", "type": "@MyType"},
        ],
    }
    expected = """template<>
inline ns1::test_struct read_unchecked<ns1::test_struct>(etl::byte_stream_reader& reader)
{
    ns1::test_struct value {};
    value.f1 = lrpc::read_unchecked<ns1::MyType>(reader);
    return value;
}
"""

    assert_decoder(func, expected, "ns1")


def test_decoder_single_field_array_of_custom_in_namespace() -> None:
    func: LrpcStructDict = {
        "name": "test_struct",
        "fields": [
            {"name": "f1", "type": "@MyType", "count": 2},
        ],
    }
    expected = """template<>
inline ns1::test_struct read_unchecked<ns1::test_struct>(etl::byte_stream_reader& reader)
{
    ns1::test_struct value {};
    lrpc::read_unchecked<lrpc::tags::array_n<ns1::MyType>>(reader, value.f1, 2);
    return value;
}
"""

    assert_decoder(func, expected, "ns1")


def test_decoder_single_field_optional_of_custom_no_namespace() -> None:
    func: LrpcStructDict = {
        "name": "test_struct",
        "fields": [
            {"name": "f1", "type": "@MyType", "count": "?"},
        ],
    }
    expected = """template<>
inline test_struct read_unchecked<test_struct>(etl::byte_stream_reader& reader)
{
    test_struct value {};
    value.f1 = lrpc::read_unchecked<lrpc::optional<MyType>>(reader);
    return value;
}
"""

    assert_decoder(func, expected)


def test_decoder_single_field_optional_of_custom_in_namespace() -> None:
    func: LrpcStructDict = {
        "name": "test_struct",
        "fields": [
            {"name": "f1", "type": "@MyType", "count": "?"},
        ],
    }
    expected = """template<>
inline ns1::test_struct read_unchecked<ns1::test_struct>(etl::byte_stream_reader& reader)
{
    ns1::test_struct value {};
    value.f1 = lrpc::read_unchecked<lrpc::optional<ns1::MyType>>(reader);
    return value;
}
"""

    assert_decoder(func, expected, "ns1")


def test_decoder_three_fields() -> None:
    func: LrpcStructDict = {
        "name": "test_struct",
        "fields": [
            {"name": "f1", "type": "@MyType", "count": "?"},
            {"name": "f2", "type": "string_2", "count": 3},
            {"name": "f3", "type": "bool"},
        ],
    }
    expected = """template<>
inline ns1::test_struct read_unchecked<ns1::test_struct>(etl::byte_stream_reader& reader)
{
    ns1::test_struct value {};
    value.f1 = lrpc::read_unchecked<lrpc::optional<ns1::MyType>>(reader);
    lrpc::read_unchecked<lrpc::tags::array_n<lrpc::tags::string_n>>(reader, value.f2, 3, 2);
    value.f3 = lrpc::read_unchecked<bool>(reader);
    return value;
}
"""

    assert_decoder(func, expected, "ns1")
