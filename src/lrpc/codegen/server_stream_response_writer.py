from lrpc.codegen.common import rw_write_params
from lrpc.codegen.cppfile import CppFile
from lrpc.core import LrpcStream, LrpcVar


# pylint: disable = too-few-public-methods
class ServerStreamResponseWriter:
    def __init__(self, file: CppFile) -> None:
        self._file = file

    def write_response(self, stream: LrpcStream) -> None:
        returns = stream.returns()

        with self._file.block(f"void {stream.name()}_response({self._response_params(returns)})"):
            if len(returns) == 0:
                self._file.write(f"this->server().transmit(this->id(), {stream.id()});")
            else:
                response = self._response_captures(returns)

                with self._file.block(f"const auto _lrpc_paramWriter = [{response}](Writer &_lrpc_writer)", ";"):
                    for r in returns:
                        self._file.write(f"lrpc::write_unchecked<{r.rw_type()}>({self._write_params(r)});")

                self._file.write(f"this->server().transmit(this->id(), {stream.id()}, _lrpc_paramWriter);")

    @staticmethod
    def _write_params(var: LrpcVar) -> str:
        return rw_write_params(var, var.name(), "_lrpc_writer")

    @staticmethod
    def _response_params(params: list[LrpcVar]) -> str:
        return ", ".join([f"{p.param_type()} {p.name()}" for p in params])

    @staticmethod
    def _response_captures(params: list[LrpcVar]) -> str:
        return ", ".join([f"&{p.name()}" for p in params])
