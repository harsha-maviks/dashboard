import pytest
from issue1 import convert

def test_to_int():
    assert convert("42", "int") == 42

def test_to_float():
    assert convert("3.5", "float") == 3.5

def test_to_bool():
    assert convert("true", "bool") is True
    assert convert("no", "bool") is False

def test_to_list():
    assert convert("a,b,c", "list") == ["a", "b", "c"]

def test_to_str():
    assert convert(10, "str") == "10"

def test_invalid_value_raises():
    with pytest.raises(ValueError):
        convert("abc", "int")

def test_unsupported_type_raises():
    with pytest.raises(TypeError):
        convert("1", "complex")