import math
import re
import struct

import pytest

from lrpc.client import LrpcDecoder, lrpc_decode
from lrpc.core import LrpcVar

from .utilities import load_test_definition

lrpc_def = load_test_definition("test_lrpc_encode_decode.lrpc.yaml")


def test_lrpc_decoder_remaining() -> None:
    var = LrpcVar({"name": "v1", "type": "uint8_t"})

    encoded = b"\xff\x00"
    decoder = LrpcDecoder(encoded, lrpc_def)
    assert decoder.remaining() == 2
    decoder.lrpc_decode(var)
    assert decoder.remaining() == 1
    assert encoded == b"\xff\x00"


def test_decode_uint8_t() -> None:
    var = LrpcVar({"name": "v1", "type": "uint8_t"})

    assert lrpc_decode(b"\x00", var, lrpc_def) == 0
    assert lrpc_decode(b"\xff", var, lrpc_def) == 255

    # decode with trailing byte
    assert lrpc_decode(b"\xff\x00", var, lrpc_def) == 255

    with pytest.raises(
        struct.error,
        match=re.escape(
            "unpack_from requires a buffer of at least 1 bytes for unpacking 1 bytes at offset 0 "
            "(actual buffer size is 0)",
        ),
    ):
        lrpc_decode(b"", var, lrpc_def)


def test_decode_int8_t() -> None:
    var = LrpcVar({"name": "v1", "type": "int8_t"})

    assert lrpc_decode(b"\x00", var, lrpc_def) == 0
    assert lrpc_decode(b"\x7f", var, lrpc_def) == 127
    assert lrpc_decode(b"\xff", var, lrpc_def) == -1
    assert lrpc_decode(b"\x80", var, lrpc_def) == -128


def test_decode_uint16_t() -> None:
    var = LrpcVar({"name": "v1", "type": "uint16_t"})

    assert lrpc_decode(b"\x00\x00", var, lrpc_def) == 0
    assert lrpc_decode(b"\xff\xff", var, lrpc_def) == 65535


def test_decode_int16_t() -> None:
    var = LrpcVar({"name": "v1", "type": "int16_t"})

    assert lrpc_decode(b"\x00\x00", var, lrpc_def) == 0
    assert lrpc_decode(b"\xff\x7f", var, lrpc_def) == 32767
    assert lrpc_decode(b"\xff\xff", var, lrpc_def) == -1
    assert lrpc_decode(b"\x00\x80", var, lrpc_def) == -32768


def test_decode_uint32_t() -> None:
    var = LrpcVar({"name": "v1", "type": "uint32_t"})

    assert lrpc_decode(b"\x00\x00\x00\x00", var, lrpc_def) == 0
    assert lrpc_decode(b"\xff\xff\xff\xff", var, lrpc_def) == (2**32) - 1


def test_decode_int32_t() -> None:
    var = LrpcVar({"name": "v1", "type": "int32_t"})

    assert lrpc_decode(b"\x00\x00\x00\x00", var, lrpc_def) == 0
    assert lrpc_decode(b"\xff\xff\xff\x7f", var, lrpc_def) == (2**31) - 1
    assert lrpc_decode(b"\xff\xff\xff\xff", var, lrpc_def) == -1
    assert lrpc_decode(b"\x00\x00\x00\x80", var, lrpc_def) == -(2**31)


def test_decode_uint64_t() -> None:
    var = LrpcVar({"name": "v1", "type": "uint64_t"})

    assert lrpc_decode(b"\x00\x00\x00\x00\x00\x00\x00\x00", var, lrpc_def) == 0
    assert lrpc_decode(b"\xff\xff\xff\xff\xff\xff\xff\xff", var, lrpc_def) == (2**64) - 1


def test_decode_int64_t() -> None:
    var = LrpcVar({"name": "v1", "type": "int64_t"})

    assert lrpc_decode(b"\x00\x00\x00\x00\x00\x00\x00\x00", var, lrpc_def) == 0
    assert lrpc_decode(b"\xff\xff\xff\xff\xff\xff\xff\x7f", var, lrpc_def) == (2**63) - 1
    assert lrpc_decode(b"\xff\xff\xff\xff\xff\xff\xff\xff", var, lrpc_def) == -1
    assert lrpc_decode(b"\x00\x00\x00\x00\x00\x00\x00\x80", var, lrpc_def) == -(2**63)


def test_decode_float() -> None:
    var = LrpcVar({"name": "v1", "type": "float"})

    assert lrpc_decode(b"\x00\x00\x00\x00", var, lrpc_def) == 0
    decoded = lrpc_decode(b"\x79\xe9\xf6\x42", var, lrpc_def)
    assert math.isclose(decoded, 123.456, abs_tol=0.00001)


def test_decode_double() -> None:
    var = LrpcVar({"name": "v1", "type": "double"})

    assert lrpc_decode(b"\x00\x00\x00\x00\x00\x00\x00\x00", var, lrpc_def) == 0
    v = lrpc_decode(b"\x77\xbe\x9f\x1a\x2f\xdd\x5e\x40", var, lrpc_def)
    assert math.isclose(float(v), 123.456)


def test_decode_bool() -> None:
    var = LrpcVar({"name": "v1", "type": "bool"})

    assert not lrpc_decode(b"\x00", var, lrpc_def)
    assert lrpc_decode(b"\x01", var, lrpc_def)
    assert lrpc_decode(b"\x02", var, lrpc_def)
    assert lrpc_decode(b"\xff", var, lrpc_def)


def test_decode_auto_string() -> None:
    var = LrpcVar({"name": "v1", "type": "string"})

    assert lrpc_decode(b"test123\x00", var, lrpc_def) == "test123"

    # no string termination
    with pytest.raises(ValueError, match="test123"):
        lrpc_decode(b"test123", var, lrpc_def)

    # trailing bytes
    assert lrpc_decode(b"test123\x00\x00", var, lrpc_def) == "test123"
    assert lrpc_decode(b"test123\x00test345\x00", var, lrpc_def) == "test123"


def test_decode_fixed_size_string() -> None:
    var = LrpcVar({"name": "v1", "type": "string_10"})

    assert lrpc_decode(b"test123\x00\x00\x00\x00", var, lrpc_def) == "test123"
    assert lrpc_decode(b"0123456789\x00", var, lrpc_def) == "0123456789"
    assert lrpc_decode(b"012\x00345\x00\x00\x00\x00", var, lrpc_def) == "012"
    assert lrpc_decode(b"012\x00345\x00\x00\x00a", var, lrpc_def) == "012"

    # trailing bytes
    assert lrpc_decode(b"0123456789\x00\x00", var, lrpc_def) == "0123456789"
    assert lrpc_decode(b"0123456789\x00\x01", var, lrpc_def) == "0123456789"

    # no string termination
    with pytest.raises(ValueError, match="String not terminated: b'01234567890'"):
        lrpc_decode(b"01234567890", var, lrpc_def)

    # too short
    with pytest.raises(
        ValueError,
        match=re.escape("Wrong string size (including string termination): expected 11, got 10"),
    ):
        lrpc_decode(b"012345678\x00", var, lrpc_def)

    # too long
    with pytest.raises(ValueError, match=re.escape("String not terminated: b'01234567890\\x00'")):
        lrpc_decode(b"01234567890\x00", var, lrpc_def)


def test_decode_auto_bytearray() -> None:
    var = LrpcVar({"name": "v1", "type": "bytearray"})

    assert lrpc_decode(b"\x07test123", var, lrpc_def) == b"test123"
    assert lrpc_decode(b"\x02test123", var, lrpc_def) == b"te"

    with pytest.raises(ValueError, match="Incomplete bytearray: expected 8 bytes but got 7"):
        lrpc_decode(b"\x08test123", var, lrpc_def)


def test_decode_array() -> None:
    var = LrpcVar({"name": "v1", "type": "uint8_t", "count": 4})

    assert lrpc_decode(b"\x01\x02\x03\x04", var, lrpc_def) == [1, 2, 3, 4]
    assert lrpc_decode(b"\x01\x02\x03\x04\x05", var, lrpc_def) == [1, 2, 3, 4]

    with pytest.raises(
        struct.error,
        match=re.escape(
            "unpack_from requires a buffer of at least 4 bytes for unpacking 1 bytes at offset 3 "
            "(actual buffer size is 3)",
        ),
    ):
        lrpc_decode(b"\x01\x02\x03", var, lrpc_def)


def test_decode_array_of_fixed_size_string() -> None:
    var = LrpcVar({"name": "v1", "type": "string_2", "count": 3})

    assert lrpc_decode(b"ab\x00cd\x00ef\x00", var, lrpc_def) == ["ab", "cd", "ef"]
    assert lrpc_decode(b"a\x00\x00cd\x00\x00\x00\x00", var, lrpc_def) == ["a", "cd", ""]
    assert lrpc_decode(b"ab\x00cd\x00ef\x00gh\x00", var, lrpc_def) == ["ab", "cd", "ef"]

    # last string not terminated
    with pytest.raises(ValueError, match=re.escape("String not terminated: b'ab\\x00cd'")):
        lrpc_decode(b"ab\x00cd", var, lrpc_def)

    # strings too long
    with pytest.raises(ValueError, match=re.escape("String not terminated: b'abc\\x00def\\x00'")):
        lrpc_decode(b"abc\x00def\x00", var, lrpc_def)

    # one string in array
    with pytest.raises(ValueError, match=re.escape("String not terminated: b'ab\\x00'")):
        lrpc_decode(b"ab\x00", var, lrpc_def)


def test_decode_array_of_auto_string() -> None:
    var = LrpcVar({"name": "v1", "type": "string", "count": 3})

    assert lrpc_decode(b"abcd\x00ef\x00\x00", var, lrpc_def) == ["abcd", "ef", ""]
    assert lrpc_decode(b"ab1\x00cd23\x00ef45\x00gh67\x00", var, lrpc_def) == [
        "ab1",
        "cd23",
        "ef45",
    ]

    # last string not terminated
    with pytest.raises(ValueError, match=re.escape("String not terminated: b'abcd\\x00ef'")):
        lrpc_decode(b"abcd\x00ef", var, lrpc_def)

    # two strings in array
    with pytest.raises(ValueError, match=re.escape("String not terminated: b'ab\\x00cd\\x00'")):
        lrpc_decode(b"ab\x00cd\x00", var, lrpc_def)


def test_decode_array_of_auto_bytearray() -> None:
    var = LrpcVar({"name": "v1", "type": "bytearray", "count": 3})

    assert lrpc_decode(b"\x04abcd\x02ef\x00", var, lrpc_def) == [b"abcd", b"ef", b""]
    assert lrpc_decode(b"\x03ab1\x04cd23\x04ef45\x04gh67", var, lrpc_def) == [
        b"ab1",
        b"cd23",
        b"ef45",
    ]

    with pytest.raises(ValueError, match="Incomplete bytearray: expected 1 bytes but got 0"):
        lrpc_decode(b"\x02cd\x01", var, lrpc_def)


def test_decode_array_of_float() -> None:
    var = LrpcVar({"name": "v1", "type": "float", "count": 2})

    decoded = lrpc_decode(b"\x00\x00\x00\x00\x79\xe9\xf6\x42", var, lrpc_def)
    assert len(decoded) == 2
    assert decoded[0] == 0
    assert math.isclose(decoded[1], 123.456, abs_tol=0.00001)


def test_decode_array_of_double() -> None:
    var = LrpcVar({"name": "v1", "type": "double", "count": 2})

    decoded = lrpc_decode(b"\x00\x00\x00\x00\x00\x00\x00\x00\x77\xbe\x9f\x1a\x2f\xdd\x5e\x40", var, lrpc_def)
    assert len(decoded) == 2
    assert decoded[0] == 0
    assert math.isclose(float(decoded[1]), 123.456)


def test_decode_optional() -> None:
    var = LrpcVar({"name": "v1", "type": "uint8_t", "count": "?"})

    assert lrpc_decode(b"\x00", var, lrpc_def) is None
    assert lrpc_decode(b"\x01\xab", var, lrpc_def) == 0xAB
    assert lrpc_decode(b"\xff\xab", var, lrpc_def) == 0xAB
    assert lrpc_decode(b"\x01\x01\x01", var, lrpc_def) == 0x01

    with pytest.raises(
        struct.error,
        match=re.escape(
            "unpack_from requires a buffer of at least 2 bytes for unpacking 1 bytes at offset 1 "
            "(actual buffer size is 1)",
        ),
    ):
        lrpc_decode(b"\x01", var, lrpc_def)


def test_decode_optional_fixed_size_string() -> None:
    var = LrpcVar({"name": "v1", "type": "string_2", "count": "?"})

    assert lrpc_decode(b"\x00", var, lrpc_def) is None
    assert lrpc_decode(b"\x01ab\x00", var, lrpc_def) == "ab"

    # trailing bytes
    assert lrpc_decode(b"\x01ab\x00\x00", var, lrpc_def) == "ab"

    with pytest.raises(ValueError, match=re.escape("String not terminated: b'\\x01ab'")):
        lrpc_decode(b"\x01ab", var, lrpc_def)


def test_decode_optional_auto_string() -> None:
    var = LrpcVar({"name": "v1", "type": "string", "count": "?"})

    assert lrpc_decode(b"\x00", var, lrpc_def) is None
    assert lrpc_decode(b"\x01ab\x00", var, lrpc_def) == "ab"

    # trailing bytes
    assert lrpc_decode(b"\x01ab\x00\x00", var, lrpc_def) == "ab"

    with pytest.raises(ValueError, match=re.escape("String not terminated: b'\\x01ab'")):
        lrpc_decode(b"\x01ab", var, lrpc_def)


def test_decode_optional_auto_bytearray() -> None:
    var = LrpcVar({"name": "v1", "type": "bytearray", "count": "?"})

    assert lrpc_decode(b"\x00", var, lrpc_def) is None
    assert lrpc_decode(b"\x01\x02ab", var, lrpc_def) == b"ab"

    # trailing bytes
    assert lrpc_decode(b"\x01\x02ab\x00\x00", var, lrpc_def) == b"ab"

    with pytest.raises(ValueError, match="Incomplete bytearray: expected 3 bytes but got 2"):
        lrpc_decode(b"\x01\x03ab", var, lrpc_def)


def test_decode_optional_float() -> None:
    var = LrpcVar({"name": "v1", "type": "float", "count": "?"})

    assert lrpc_decode(b"\x00", var, lrpc_def) is None
    decoded = lrpc_decode(b"\x01\x79\xe9\xf6\x42", var, lrpc_def)
    assert math.isclose(decoded, 123.456, abs_tol=0.00001)


def test_decode_optional_double() -> None:
    var = LrpcVar({"name": "v1", "type": "double", "count": "?"})

    assert lrpc_decode(b"\x00", var, lrpc_def) is None
    v = lrpc_decode(b"\x01\x77\xbe\x9f\x1a\x2f\xdd\x5e\x40", var, lrpc_def)
    assert math.isclose(float(v), 123.456)


def test_decode_struct_not_in_def() -> None:
    var = LrpcVar({"name": "v1", "type": "struct@not_in_def"})

    with pytest.raises(ValueError, match="No struct not_in_def in LRPC definition test_LrpcVar"):
        lrpc_decode(b"\xd7\x11\x7b\x01", var, lrpc_def)


def test_decode_struct() -> None:
    var = LrpcVar({"name": "v1", "type": "struct@MyStruct1"})

    assert lrpc_decode(b"\xd7\x11\x7b\x01", var, lrpc_def) == {
        "f1": 123,
        "f0": 4567,
        "f2": True,
    }

    #  trailing bytes
    assert lrpc_decode(b"\xd7\x11\x7b\x01\x00", var, lrpc_def) == {
        "f1": 123,
        "f0": 4567,
        "f2": True,
    }

    with pytest.raises(
        struct.error,
        match=re.escape(
            "unpack_from requires a buffer of at least 4 bytes for unpacking 1 bytes at offset 3 "
            "(actual buffer size is 3)",
        ),
    ):
        lrpc_decode(b"\xd7\x11\x7b", var, lrpc_def)


def test_decode_optional_struct() -> None:
    var = LrpcVar({"name": "v1", "type": "struct@MyStruct1", "count": "?"})

    assert lrpc_decode(b"\x00", var, lrpc_def) is None
    assert lrpc_decode(b"\x01\xd7\x11\x7b\x01", var, lrpc_def) == {
        "f1": 123,
        "f0": 4567,
        "f2": True,
    }


def test_decode_nested_struct() -> None:
    var = LrpcVar({"name": "v1", "type": "struct@MyStruct2"})

    assert lrpc_decode(b"\xd7\x11\x7b\x01", var, lrpc_def) == {"f0": {"f1": 123, "f0": 4567, "f2": True}}


def test_decode_enum() -> None:
    var = LrpcVar({"name": "v1", "type": "enum@MyEnum1"})

    assert lrpc_decode(b"\x00", var, lrpc_def) == "test1"
    assert lrpc_decode(b"\x37", var, lrpc_def) == "test2"

    with pytest.raises(ValueError, match=re.escape("Value 34 (0x22) is not valid for enum MyEnum1")):
        lrpc_decode(b"\x22", var, lrpc_def)


def test_decode_optional_enum() -> None:
    var = LrpcVar({"name": "v1", "type": "enum@MyEnum1", "count": "?"})

    assert lrpc_decode(b"\x00", var, lrpc_def) is None
    assert lrpc_decode(b"\x01\x37", var, lrpc_def) == "test2"


def test_decode_array_of_struct() -> None:
    var = LrpcVar({"name": "v1", "type": "struct@MyStruct2", "count": 2})

    decoded = lrpc_decode(b"\xd7\x11\x7b\x01\x11\x22\x33\x00", var, lrpc_def)

    assert len(decoded) == 2
    assert decoded[0] == {"f0": {"f1": 123, "f0": 4567, "f2": True}}
    assert decoded[1] == {"f0": {"f1": 51, "f0": 8721, "f2": False}}


def test_decode_after_non_ascii_auto_string() -> None:
    decoder = LrpcDecoder(b"h\xc3\xa9llo\x00\x07", lrpc_def)

    assert decoder.lrpc_decode(LrpcVar({"name": "v1", "type": "string"})) == "h\u00e9llo"
    assert decoder.lrpc_decode(LrpcVar({"name": "v2", "type": "uint8_t"})) == 7
    assert decoder.remaining() == 0
