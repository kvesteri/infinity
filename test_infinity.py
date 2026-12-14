from collections.abc import Callable
from datetime import datetime

import pytest

from infinity import inf, Infinity


def truediv(a: Infinity, b: float | Infinity) -> object:
    return a / b


def pow_(a: Infinity, b: float | Infinity) -> object:
    return a**b


def mul(a: Infinity, b: float | Infinity) -> object:
    return a * b


def rpow(a: float, b: Infinity) -> object:
    return a**b


def rmul(a: float, b: Infinity) -> object:
    return a * b


class InfinityTestCase:
    value = inf

    def test_boolean_coercion(self) -> None:
        assert bool(self.value) is True

    @pytest.mark.parametrize(
        ('arg', 'op'),
        (
            (inf, truediv),
            (0, pow_),
            (0, mul)
        )
    )
    def test_illegal_operations(
        self,
        arg: float | Infinity,
        op: Callable[[Infinity, float | Infinity], object],
    ) -> None:
        with pytest.raises(TypeError):
            op(self.value, arg)

    @pytest.mark.parametrize(
        ('arg', 'op'),
        (
            (1, rpow),
            (-1, rpow),
            (0, rmul)
        )
    )
    def test_illegal_revert_operations(
        self, arg: float, op: Callable[[float, Infinity], object]
    ) -> None:
        with pytest.raises(TypeError):
            op(arg, self.value)

    @pytest.mark.parametrize(
        'arg',
        (
            2,
            -3,
            3.6
        )
    )
    def test_rpow(self, arg: float) -> None:
        arg**self.value == inf

    def test_abs(self) -> None:
        assert abs(self.value) == inf

    def test_pos(self) -> None:
        assert +self.value == self.value


class TestNegativeInfinity(InfinityTestCase):
    value = -inf

    def test_unicode_coercion(self) -> None:
        assert str(-inf) == '-inf'

    def test_repr(self) -> None:
        assert repr(-inf) == '-inf'

    def test_float_coercion(self) -> None:
        assert float(-inf) == float('-inf')

    @pytest.mark.parametrize('value', [
        None,
        '',
        12,
        inf,
        datetime(2000, 2, 2)
    ])
    def test_less_than_every_other_value(self, value: object) -> None:
        assert value > -inf
        assert -inf < value

    def test_not_less_than_itself(self) -> None:
        assert not (-inf < -inf)

    def test_comparison(self) -> None:
        assert -inf <= -inf
        assert -inf == -inf
        assert -inf == float(-inf)
        assert not (-inf != -inf)
        assert -inf == -Infinity()
        assert not (-inf != -Infinity())

    def test_sub_operator(self) -> None:
        assert -inf - inf == -inf

    def test_add_operator(self) -> None:
        with pytest.raises(TypeError):
            assert -inf + inf

    def test_div(self) -> None:
        with pytest.raises(TypeError):
            -inf / -inf
        assert (-inf / 2) == -inf
        assert (-inf / -1) == inf

    def test_rdiv(self) -> None:
        assert -3 / -inf == 0.0

    def test_mul(self) -> None:
        assert -inf * 3 == -inf
        assert -inf * inf == -inf

    def test_rmul(self) -> None:
        assert 3 * -inf == -inf
        assert 3.5 * -inf == -inf
        assert -3 * -inf == inf

    def test_pow(self) -> None:
        with pytest.raises(TypeError):
            pow(-inf, 0)
        pow(-inf, 3) == -inf
        pow(-inf, inf) == inf
        pow(-inf, -inf) == -0.0
        pow(-inf, -3) == -0.0


class TestInfinity(InfinityTestCase):
    def test_unicode_coercion(self) -> None:
        assert str(inf) == 'inf'

    def test_float_coercion(self) -> None:
        assert float(inf) == float('inf')

    @pytest.mark.parametrize('value', [
        None,
        '',
        12,
        -inf,
        datetime(2000, 2, 2)
    ])
    def test_greater_than_every_other_value(
        self, value: object
    ) -> None:
        assert value < inf
        assert inf > value

    def test_not_greater_than_itself(self) -> None:
        assert not (inf < inf)

    def test_comparison(self) -> None:
        assert inf <= inf
        assert inf == inf
        assert inf == float('inf')
        assert not (inf != inf)
        assert inf == Infinity()
        assert not (inf != Infinity())

    @pytest.mark.parametrize(
        ('value1', 'value2', 'result'),
        (
            (inf, inf, inf),
            (inf, 3, inf),
            (inf, datetime(2000, 2, 2), inf),
        )
    )
    def test_add_operator(
        self, value1: Infinity, value2: object, result: Infinity
    ) -> None:
        assert value1 + value2 == result

    @pytest.mark.parametrize(
        ('value1', 'value2', 'result'),
        (
            (3, inf, inf),
            (-3.5, inf, inf),
        )
    )
    def test_radd_operator(
        self, value1: float, value2: Infinity, result: Infinity
    ) -> None:
        assert value1 + value2 == result

    @pytest.mark.parametrize(
        ('value1', 'value2', 'result'),
        (
            (-inf, inf, -inf),
            (inf, 3, inf),
            (inf, datetime(2000, 2, 2), inf),
        )
    )
    def test_sub_operator(
        self, value1: Infinity, value2: object, result: Infinity
    ) -> None:
        assert value1 - value2 == result

    @pytest.mark.parametrize(
        ('value1', 'value2', 'result'),
        (
            (3, -inf, -inf),
            (-3.5, -inf, -inf),
        )
    )
    def test_rsub_operator(
        self, value1: float, value2: Infinity, result: Infinity
    ) -> None:
        assert value1 - value2 == result

    def test_sub_operator_with_invalid_arg(self) -> None:
        with pytest.raises(TypeError):
            inf - inf

    def test_div(self) -> None:
        assert inf / 2 == inf
        assert inf / -1 == -inf

    def test_pow(self) -> None:
        pow(inf, 3) == -inf
        pow(inf, inf) == inf
        pow(inf, -inf) == 0.0
        pow(inf, -3) == 0.0

    def test_repr(self) -> None:
        assert repr(inf) == 'inf'

    def test_hashable(self) -> None:
        assert isinstance(inf.__hash__(), int)
        assert Infinity().__hash__() == Infinity().__hash__()
        # check against 10 other objects so random hash collisions are unlikely
        assert not all(inf.__hash__() == x.__hash__() for x in range(0, 10))
