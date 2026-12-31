from lrpc.codegen.common import rw_read_params
from lrpc.codegen.cppfile import CppFile
from lrpc.codegen.utils import SHIM_PARAM_PREFIX
from lrpc.core import LrpcStream, LrpcVar


# pylint: disable = too-few-public-methods
class ClientStreamShimWriter:
    def __init__(self, file: CppFile) -> None:
        self._file = file

    def write_shim(self, stream: LrpcStream) -> None:
        with self._file.block(f"void {stream.name()}_shim(Reader& reader)"):
            for p in stream.params():
                self._write_param_readers(p)

            param_list = ", ".join([SHIM_PARAM_PREFIX + p.name() for p in stream.params()])
            self._file.write(f"{stream.name()}({param_list});")

    def _write_param_readers(self, param: LrpcVar) -> None:
        name = SHIM_PARAM_PREFIX + param.name()
        if param.is_array():
            self._file.write(f"{param.field_type()} {name};")
            assignment = ""
        else:
            assignment = f"const auto {name} = "

        self._file.write(f"{assignment}lrpc::read_unchecked<{param.rw_type()}>({rw_read_params(param, name)});")
