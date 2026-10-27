def _to_bool(v):
    s = str(v).strip().lower()
    if s in ("true", "yes", "1"):
        return True
    if s in ("false", "no", "0"):
        return False
    raise ValueError(f"Cannot convert {v!r} to bool")

_CONVERTERS = {
    "int": int,
    "float": float,
    "str": str,
    "bool": _to_bool,
    "list": lambda v: [x.strip() for x in str(v).split(",")],
}

def convert(value, target):
    if target not in _CONVERTERS:
        raise TypeError(f"Unsupported type: {target}")
    return _CONVERTERS[target](value)