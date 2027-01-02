import logging
import re

import pytest

from lrpc.errors import LrpcDefinitionError
from lrpc.utils import load_lrpc_def


def assert_log_entries(expected_entries: list[str], actual: str) -> None:
    actual_entries = actual.splitlines()
    assert len(actual_entries) == len(expected_entries)
    for e in expected_entries:
        assert e in actual


def test_duplicate_enum_field_names(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: a
    id: 0
    functions:
      - name: a
        id: 0
enums:
  - name: e0
    fields:
      - name: f
        id: 0
      - name: f
        id: 1
  - name: e1
    fields:
      - name: g
        id: 0
      - name: g
        id: 1
"""
    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(["Duplicate field name in enum e0: f", "Duplicate field name in enum e1: g"], caplog.text)


def test_duplicate_enum_field_ids(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: a
    id: 0
    functions:
      - name: a
        id: 0
enums:
  - name: e0
    fields:
      - name: f0
        id: 111
      - name: f1
        id: 111
  - name: "e1"
    fields:
      - name: f0
        id: 222
      - name: f1
        id: 222
"""
    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(["Duplicate field id in enum e0: 111", "Duplicate field id in enum e1: 222"], caplog.text)


def test_duplicate_enum_names(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: a
    id: 0
    functions:
      - name: a
        id: 0
enums:
  - name: e0
    fields:
      - name: f0
        id: 111
  - name: e0
    fields:
      - name: f1
        id: 222
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(["Duplicate name: e0"], caplog.text)


def test_duplicate_struct_names(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: a
    id: 0
    functions:
      - name: a
        id: 0
structs:
  - name: "s0"
    fields:
      - name: f0
        type: uint64_t
  - name: "s0"
    fields:
      - name: f1
        type: bool
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(["Duplicate name: s0"], caplog.text)


def test_duplicate_names(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: "s0"
    id: 0
    functions:
      - name: a
        id: 0
structs:
  - name: "s1"
    fields:
      - name: f0
        type: uint64_t
enums:
  - name: "s2"
    fields:
      - name: f1
        id: 111
constants:
  - name: s0
    value: 123
  - name: s1
    value: 123
  - name: s2
    value: 123
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(["Duplicate name: s0", "Duplicate name: s1", "Duplicate name: s2"], caplog.text)


def test_duplicate_struct_field_names(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: a
    id: 0
    functions:
      - name: a
        id: 0
structs:
  - name: "s0"
    fields:
      - name: f
        type: int8_t
      - name: f
        type: float
  - name: "s1"
    fields:
      - name: g
        type: bool
      - name: g
        type: uint32_t
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(["Duplicate field name in struct s0: f", "Duplicate field name in struct s1: g"], caplog.text)


def test_duplicate_service_names(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: s0
    id: 0
    functions:
      - name: f0
        id: 0
  - name: s0
    id: 1
    functions:
      - name: f1
        id: 1
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(["Duplicate name: s0", "Duplicate name: s0_shim"], caplog.text)


def test_service_name_equals_definition_name(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: test
    functions:
      - name: f0
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(["Duplicate name: test"], caplog.text)


def test_service_name_equals_definition_name_shim(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test_shim
services:
  - name: test
    functions:
      - name: f0
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(["Duplicate name: test_shim"], caplog.text)


def test_duplicate_service_ids(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: s0
    id: 111
    functions:
      - name: f0
        id: 0
  - name: s1
    id: 111
    functions:
      - name: f1
        id: 1
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(["Duplicate service id: 111"], caplog.text)


def test_duplicate_function_ids(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: s0
    id: 0
    functions:
      - name: f0
        id: 111
      - name: f1
        id: 111
  - name: s1
    id: 1
    functions:
      - name: f0
        id: 111
      - name: f1
        id: 111
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(
        ["Duplicate function id in service s0: 111", "Duplicate function id in service s1: 111"],
        caplog.text,
    )


def test_duplicate_function_and_stream_ids(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: srv0
    functions:
      - name: f0
        id: 111
    streams:
      - name: s0
        id: 111
        origin: client
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(
        ["Duplicate stream id in service srv0: 111"],
        caplog.text,
    )


def test_duplicate_stream_and_function_ids(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: srv0
    streams:
      - name: s0
        id: 111
        origin: client
    functions:
      - name: f0
        id: 111
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(
        ["Duplicate stream id in service srv0: 111"],
        caplog.text,
    )


def test_duplicate_function_names(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: s0
    id: 0
    functions:
      - name: f0
        id: 111
      - name: f0
        id: 222
  - name: s1
    id: 1
    functions:
      - name: f1
        id: 111
      - name: f1
        id: 222
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(
        ["Duplicate function name in service s0: f0", "Duplicate function name in service s1: f1"],
        caplog.text,
    )


def test_duplicate_stream_names(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: s0
    streams:
      - name: str0
        origin: server
      - name: str0
        origin: client
  - name: s1
    streams:
      - name: str1
        origin: server
      - name: str1
        origin: server

"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(
        ["Duplicate stream name in service s0: str0", "Duplicate stream name in service s1: str1"],
        caplog.text,
    )


def test_duplicate_function_and_stream_names(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: s0
    streams:
      - name: x0
        origin: server
    functions:
      - name: x0
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(
        ["Duplicate stream name in service s0: x0"],
        caplog.text,
    )


def test_invalid_function_name_shim(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: s0
    functions:
      - { name: "s0_shim" }
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(
        [
            "Invalid function name s0_shim in service s0. This name is incompatible with the generated code",
        ],
        caplog.text,
    )


def test_invalid_function_name_id(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: s0
    functions:
      - { name: "id" }
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(
        [
            "Invalid function name id in service s0. This name is reserved for LotusRPC internal use",
        ],
        caplog.text,
    )


def test_invalid_function_name_server(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: s0
    functions:
      - { name: "server" }
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(
        [
            "Invalid function name server in service s0. This name is reserved for LotusRPC internal use",
        ],
        caplog.text,
    )


def test_invalid_function_name_request_stop(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: s0
    functions:
      - { name: "requestStop" }
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(
        [
            "Invalid function name requestStop in service s0. This name is reserved for LotusRPC internal use",
        ],
        caplog.text,
    )


def test_invalid_stream_name_shim(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: s0
    streams:
      - { name: "s0_shim", origin: client }
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(
        [
            "Invalid stream name s0_shim in service s0. This name is incompatible with the generated code",
        ],
        caplog.text,
    )


def test_invalid_stream_name_id(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: s0
    streams:
      - { name: "id", origin: server }
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(
        [
            "Invalid stream name id in service s0. This name is reserved for LotusRPC internal use",
        ],
        caplog.text,
    )


def test_invalid_stream_name_server(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: s0
    streams:
      - { name: "server", origin: server }
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(
        [
            "Invalid stream name server in service s0. This name is reserved for LotusRPC internal use",
        ],
        caplog.text,
    )


def test_invalid_stream_name_request_stop(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: s0
    streams:
      - { name: "requestStop", origin: client }
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(
        [
            "Invalid stream name requestStop in service s0. This name is reserved for LotusRPC internal use",
        ],
        caplog.text,
    )


def test_duplicate_server_name(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: "server"
services:
  - name: server
    functions:
      - { name: f0 }
constants:
  - name: server
    cppType: bool
    value: true
enums:
  - { name: server, fields: [V0]}
structs:
  - name: server
    fields: [{name: f1, type: bool}]
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    errors = caplog.text.splitlines()
    assert len(errors) == 1
    assert caplog.text.count("Duplicate name: server") == 1


def test_duplicate_constant_names(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
constants:
  - name : c0
    value : 1
  - name : c0
    value : 2
  - name : c1
    value : 1
  - name : c1
    value : 2
services:
  - name: s0
    functions:
      - name: f0
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(["Duplicate name: c0", "Duplicate name: c1"], caplog.text)


def test_duplicate_function_param_names(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: s1
    functions:
      - name: f1
        params:
          - { name: p0, type: bool }
          - { name: p0, type: int8_t }
      - name: f2
        params:
          - { name: p0, type: bool }
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(["Duplicate name in s1.f1: p0"], caplog.text)


def test_duplicate_function_return_names(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: s1
    functions:
      - name: f1
        returns:
          - { name: r0, type: bool }
          - { name: r0, type: int8_t }
      - name: f2
        returns:
          - { name: r0, type: bool }
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(["Duplicate name in s1.f1: r0"], caplog.text)


def test_duplicate_function_param_and_return_names(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: s1
    functions:
      - name: f1
        params:
          - { name: x0, type: bool }
        returns:
          - { name: x0, type: string }
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(["Duplicate name in s1.f1: x0"], caplog.text)


def test_duplicate_function_param_and_returns_alias_names(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: s1
    functions:
      - name: f1
        params:
          - { name: x0, type: bool }
        returns:
          - { name: r0, type: string }
        returns_alias: x0
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(["Duplicate name in s1.f1: x0"], caplog.text)


def test_duplicate_function_return_and_returns_alias_names(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: s1
    functions:
      - name: f1
        params:
          - { name: x0, type: bool }
        returns:
          - { name: r0, type: string }
        returns_alias: r0
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(["Duplicate name in s1.f1: r0"], caplog.text)


def test_function_composite_return_name_matches_parameter_name(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: s1
    functions:
      - name: f1
        params:
          - { name: a_b, type: bool }
        returns:
          - { name: a, type: string }
          - { name: b, type: string }
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(["Composite function return name matches a parameter name in s1.f1: a_b"], caplog.text)


def test_duplicate_server_stream_param_names(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: srv1
    streams:
      - name: s1
        params:
          - { name: p0, type: bool }
          - { name: p0, type: int8_t }
        origin: server
      - name: s2
        params:
          - { name: p0, type: bool }
          - { name: final, type: int64_t }
        origin: server
        finite: true
      - name: s3
        params:
          - { name: p0, type: bool }
        origin: server
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(
        [
            "Duplicate name in srv1.s1: p0",
            "Duplicate name in srv1.s2: final",
        ],
        caplog.text,
    )


def test_duplicate_client_stream_param_names(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: srv1
    streams:
      - name: s1
        params:
          - { name: p0, type: bool }
          - { name: p0, type: int8_t }
        origin: client
      - name: s2
        params:
          - { name: p0, type: bool }
          - { name: final, type: int64_t }
        origin: client
        finite: true
      - name: s3
        params:
          - { name: p0, type: bool }
        origin: client
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match="Errors detected in LRPC definition"):
        load_lrpc_def(rpc_def)

    assert_log_entries(
        [
            "Duplicate name in srv1.s1: p0",
            "Duplicate name in srv1.s2: final",
        ],
        caplog.text,
    )


def test_undeclared_custom_type(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
settings:
  namespace: "a"
services:
  - name: s0
    id: 0
    functions:
      - name: f0
        id: 111
        params:
          - name: p0
            type: "@MyType1"
        returns:
          - name: r0
            type: "@MyType2"
          - name: r1
            type: "@MyType2"
      - name: f1
        id: 222
        params:
          - name: p0
            type: "@MyType0"
          - name: "p1"
            type: "@MyType4"
        returns:
          - name: r0
            type: bool
structs:
  - name: "MyType0"
    fields:
      - name: f0
        type: "@MyType3"
      - name: f1
        type: "int8_t"
enums:
  - name: "MyType4"
    fields:
      - name: f1
        id: 0
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match="Errors detected in LRPC definition"):
        load_lrpc_def(rpc_def)

    assert_log_entries(
        ["Undeclared custom type: MyType1", "Undeclared custom type: MyType2", "Undeclared custom type: MyType3"],
        caplog.text,
    )


def test_unused_custom_type(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: srv0
    functions:
      - name: f0
        params:
          - { name: p0, type: bool }
structs:
  - name: s0
    fields:
      - { name: f0, type: bool }
enums:
  - name: e0
    fields: [f0]
"""

    caplog.set_level(logging.WARNING)
    load_lrpc_def(rpc_def, warnings_as_errors=False)
    assert_log_entries(["Unused custom type: s0", "Unused custom type: e0"], caplog.text)


def test_warnings_as_error(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: srv0
    functions:
      - name: f0
        params:
          - { name: p0, type: bool }
structs:
  - name: my_struct
    fields:
      - { name: maybe, type: bool }
enums:
  - name: colors
    fields: [yellow, green]
"""

    caplog.set_level(logging.WARNING)

    caplog.clear()

    with pytest.raises(
        LrpcDefinitionError,
        match=re.escape("Warnings treated as error: "),
    ):
        load_lrpc_def(rpc_def, warnings_as_errors=True)

    assert_log_entries(["Unused custom type: my_struct", "Unused custom type: colors"], caplog.text)


def test_custom_type_is_not_unused_in_server_stream(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: srv0
    streams:
      - name: s0
        origin: server
        params:
          - { name: p0, type: "@s0" }
          - { name: p1, type: "@e0" }
structs:
  - name: s0
    fields:
      - { name: f0, type: bool }
enums:
  - name: e0
    fields: [f0]
"""

    caplog.set_level(logging.WARNING)
    load_lrpc_def(rpc_def)
    assert_log_entries([], caplog.text)


def test_custom_type_is_not_unused_in_client_stream(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: srv0
    streams:
      - name: s0
        origin: client
        params:
          - { name: p0, type: "@s0" }
          - { name: p1, type: "@e0" }
structs:
  - name: s0
    fields:
      - { name: f0, type: bool }
enums:
  - name: e0
    fields: [f0]
"""

    caplog.set_level(logging.WARNING)
    load_lrpc_def(rpc_def)
    assert_log_entries([], caplog.text)


def test_service_id_out_of_range(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: s0
    id: 254
    functions:
      - name: f0
  - name: s1
    id: 255
    functions:
      - name: f0
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("255 is greater than the maximum of 254")):
        load_lrpc_def(rpc_def)


def test_returns_alias_specified_without_returns(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: srv0
    functions:
      - name: f0
        returns_alias: five_doubles
"""

    caplog.set_level(logging.WARNING)
    load_lrpc_def(rpc_def, warnings_as_errors=False)
    assert_log_entries(["returns_alias specified for function without returns: srv0.f0"], caplog.text)


def test_duplicate_returns_alias_in_same_service(caplog: pytest.LogCaptureFixture) -> None:
    rpc_def = """name: test
services:
  - name: s1
    functions:
      - name: f1
        returns:
          - { name: a, type: uint8_t }
          - { name: b, type: uint16_t }
        returns_alias: my_alias
      - name: f2
        returns:
          - { name: c, type: uint8_t }
          - { name: d, type: uint16_t }
        returns_alias: my_alias
"""

    caplog.set_level(logging.ERROR)
    with pytest.raises(LrpcDefinitionError, match=re.escape("Errors detected in LRPC definition")):
        load_lrpc_def(rpc_def)

    assert_log_entries(["Duplicate returns_alias in s1: my_alias"], caplog.text)


def test_same_returns_alias_in_different_services() -> None:
    rpc_def = """name: test
services:
  - name: s1
    functions:
      - name: f1
        returns:
          - { name: a, type: uint8_t }
          - { name: b, type: uint16_t }
        returns_alias: my_alias
  - name: s2
    id: 1
    functions:
      - name: f1
        returns:
          - { name: a, type: uint8_t }
          - { name: b, type: uint16_t }
        returns_alias: my_alias
"""

    lrpc_def = load_lrpc_def(rpc_def)
    assert lrpc_def.services()[0].functions()[0].returns_alias() == "my_alias"
    assert lrpc_def.services()[1].functions()[0].returns_alias() == "my_alias"


def test_additional_properties_not_allowed() -> None:
    rpc_def = """name: test
services:
  - name: srv0
    functions:
      - name: f0
user_defined_property: 10
"""

    with pytest.raises(
        LrpcDefinitionError,
        match=re.escape("Additional properties are not allowed ('user_defined_property' was unexpected)"),
    ):
        load_lrpc_def(rpc_def)
