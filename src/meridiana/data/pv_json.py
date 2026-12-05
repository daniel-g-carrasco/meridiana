"""JSON numbers for PV exchange and for the untouched fields of a native copy."""
from decimal import Decimal, DecimalException
import hashlib
import json

MAX_BYTES = 32 << 20


def _pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"duplicate JSON name: {key}")
        result[key] = value
    return result


def _constant(value):
    raise ValueError(f"non-finite JSON number: {value}")


def loads(raw):
    try:
        return json.loads(raw.decode("utf-8") if isinstance(raw, bytes) else raw,
                          object_pairs_hook=_pairs, parse_float=Decimal, parse_constant=_constant)
    except (DecimalException, RecursionError, UnicodeError) as error:
        raise ValueError("invalid or unsupported JSON") from error


def _number(value, canonical):
    number = Decimal(str(value))
    if not number.is_finite():
        return _constant(str(value))
    if not canonical:
        return str(value)
    if not number:
        return "0"
    sign, digits, exponent = number.as_tuple()
    text = "".join(map(str, digits))
    stripped = text.rstrip("0")
    return ("-" if sign else "") + stripped + "e" + str(exponent + len(text) - len(stripped))


def encode(value, *, canonical=False, indent=None, depth=0):
    """Yield exact JSON fragments. Canonical numbers compare by value without a Decimal context."""
    if depth > 64:
        raise ValueError("JSON exceeds the nesting limit")
    if type(value) in (int, float, Decimal):
        yield _number(value, canonical)
    elif isinstance(value, (dict, list, tuple)):
        is_object = isinstance(value, dict)
        yield "{" if is_object else "["
        for index, item in enumerate(sorted(value) if is_object and canonical else value):
            if index:
                yield ","
            if indent is not None:
                yield "\n" + " " * (indent * (depth + 1))
            if is_object:
                yield json.dumps(item, ensure_ascii=False)
                yield ": " if indent is not None else ":"
                item = value[item]
            yield from encode(item, canonical=canonical, indent=indent, depth=depth + 1)
        if value and indent is not None:
            yield "\n" + " " * (indent * depth)
        yield "}" if is_object else "]"
    else:
        yield json.dumps(value, ensure_ascii=False, allow_nan=False)


def dumps(value):
    return "".join(encode(value))


def digest(value):
    result = hashlib.sha256()
    for part in encode(value, canonical=True):
        result.update(part.encode("utf-8"))
    return result.hexdigest()


def native_numbers(value):
    """An ordinary Meridiana model uses floats. Keep the original document for the copy."""
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, dict):
        return {key: native_numbers(item) for key, item in value.items()}
    if isinstance(value, list):
        return [native_numbers(item) for item in value]
    return value
