from collections.abc import Callable

from lrpc.codegen.cppfile import CppFile
from lrpc.core import LrpcVar


def optionally_in_namespace(file: CppFile, fun: Callable[..., None], namespace: str | None) -> None:
    if namespace:
        with file.block(f"namespace {namespace}"):
            fun()
    else:
        fun()


def shim_param_name(var: LrpcVar) -> str:
    """Name of the local variable that holds a parameter in a shim.

    The prefix makes sure that the local variable does not hide
    the function to call or any other member of the service class
    """
    return f"_lrpc_p_{var.name()}"
