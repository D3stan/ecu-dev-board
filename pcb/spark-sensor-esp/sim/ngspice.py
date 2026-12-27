"""Run a netlist in the ngspice library that comes with KiCad. No other install needed."""
import ctypes as C
import os

LIB = os.environ.get("NGSPICE_LIB",
    "/Applications/KiCad/KiCad.app/Contents/Frameworks/libngspice.0.dylib")


class _Vec(C.Structure):
    _fields_ = [("name", C.c_char_p), ("type", C.c_int), ("flags", C.c_short),
                ("real", C.POINTER(C.c_double)), ("comp", C.c_void_p), ("length", C.c_int)]


_text = []
_PUT = C.CFUNCTYPE(C.c_int, C.c_char_p, C.c_int, C.c_void_p)
_EXIT = C.CFUNCTYPE(C.c_int, C.c_int, C.c_bool, C.c_bool, C.c_int, C.c_void_p)
_put = _PUT(lambda s, i, u: _text.append(s.decode(errors="replace")) or 0)
_exit = _EXIT(lambda *a: 0)
_ng = C.CDLL(LIB)
_ng.ngGet_Vec_Info.restype = C.POINTER(_Vec)
_ng.ngGet_Vec_Info.argtypes = [C.c_char_p]
_ng.ngSpice_Init(_put, None, _exit, None, None, None, None)


def run(netlist, want):
    """Return {name: [values]} for the names in want, plus 'time'."""
    _text.clear()
    lines = [s.encode() for s in netlist.strip().splitlines()] + [None]
    _ng.ngSpice_Command(b"destroy all")
    _ng.ngSpice_Command(b"remcirc")
    _ng.ngSpice_Circ((C.c_char_p * len(lines))(*lines))
    _ng.ngSpice_Command(b"run")
    out = {}
    for name in ["time", *want]:
        p = _ng.ngGet_Vec_Info(name.encode())
        if not p or p.contents.length < 2:
            raise RuntimeError(f"ngspice gave no {name}:\n" + "\n".join(_text[-25:]))
        out[name] = p.contents.real[:p.contents.length]
    return out
