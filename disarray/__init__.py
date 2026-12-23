"""Disarray — لغة برمجة مُصرَّفة بكود حروف.

    from disarray import run_source
    run_source('print("Hello")')
"""

__version__ = "4.0.0a5.post13"

from .errors import (DisarrayError, IndexErr, IOErr, KeyErr, NameErr,
                     RuntimeErr, SyntaxErr, TypeErr, ValueErr)
from .runtime import (compile_source, compile_to_letters, load_letters,
                      make_vm, run_source, run_unit)
from .frontend_v4 import parse_to_ir, analyze_source
from .ir import IRModule, IRNode, IRValidationError, from_dict as load_ir, validate_ir
from .mir import MIRModule, MIRValidationError, lower_to_mir, verify_mir
from .mir_runtime import MIRExecutionEngine, MIRExecutionResult, execute_mir
from .mir_cbackend import MIRCBackendError, generate_mir_c, mir_function_symbols
from .rootmaps import RootMapError, RootMapPlan, build_root_maps

__all__ = [
    "__version__", "run_source", "compile_source", "compile_to_letters",
    "load_letters", "make_vm", "run_unit", "parse_to_ir", "analyze_source", "IRModule", "IRNode", "IRValidationError", "load_ir", "validate_ir", "MIRModule", "MIRValidationError", "lower_to_mir", "verify_mir", "MIRExecutionEngine", "MIRExecutionResult", "execute_mir", "MIRCBackendError", "generate_mir_c", "mir_function_symbols", "RootMapError", "RootMapPlan", "build_root_maps", "DisarrayError", "SyntaxErr",
    "TypeErr", "NameErr", "ValueErr", "IndexErr", "KeyErr", "RuntimeErr", "IOErr",
]