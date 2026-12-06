# test_calculator.py  ->  YOUR TESTS (checks calculator.py)
#
# How to run (from the week1/day2 folder):
#     pytest 01_pytest/simple_example -v

import pytest

from calculator import add, subtract, multiply, divide


# Test 1: add should give the right answer
def test_add():
    assert add(2, 3) == 5


# Test 2: subtract should give the right answer
def test_subtract():
    assert subtract(10, 4) == 6


# Test 3: multiply should give the right answer
def test_multiply():
    assert multiply(2, 3) == 6


# Test 4: divide should give the right answer
def test_divide():
    assert divide(10, 2) == 5


# Test 5: dividing by zero SHOULD give an error
def test_divide_by_zero():
    with pytest.raises(ZeroDivisionError):
        divide(10, 0)
