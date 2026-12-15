import math
import operator
from collections.abc import Callable
from datetime import datetime, UTC
from decimal import Decimal
from fractions import Fraction

import pytest

from infinity import inf, Infinity

BinaryOp = Callable[[object, object], object]


class InfinityTestCase:
    value = inf

    def test_boolean_coercion(self) -> None:
        assert bool(self.value) is True

    @pytest.mark.parametrize(
        ('arg', 'op'),
        [
            (inf, operator.truediv),
            (0, operator.pow),
            (0, operator.mul),
        ],
    )
    def test_illegal_operations(self, arg: object, op: BinaryOp) -> None:
        with pytest.raises(TypeError):
            op(self.value, arg)

    @pytest.mark.parametrize(
        ('arg', 'op'),
        [
            (1, operator.pow),
            (-1, operator.pow),
            (0, operator.mul),
        ],
    )
    def test_illegal_revert_operations(
        self,
        arg: object,
        op: BinaryOp,
    ) -> None:
        with pytest.raises(TypeError):
            op(arg, self.value)

    def test_timetuple(self) -> None:
        assert self.value.timetuple() == ()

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

    @pytest.mark.parametrize(
        'value',
        [
            None,
            '',
            12,
            inf,
            datetime(2000, 2, 2, tzinfo=UTC),
        ],
    )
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


class TestInfinity(InfinityTestCase):
    def test_unicode_coercion(self) -> None:
        assert str(inf) == 'inf'

    def test_float_coercion(self) -> None:
        assert float(inf) == float('inf')

    @pytest.mark.parametrize(
        'value',
        [
            None,
            '',
            12,
            -inf,
            datetime(2000, 2, 2, tzinfo=UTC),
        ],
    )
    def test_greater_than_every_other_value(
        self,
        value: object,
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
        [
            (inf, inf, inf),
            (inf, 3, inf),
            (inf, datetime(2000, 2, 2, tzinfo=UTC), inf),
            (3, inf, inf),
            (-3.5, inf, inf),
        ],
    )
    def test_add_operator(
        self,
        value1: object,
        value2: object,
        result: object,
    ) -> None:
        assert operator.add(value1, value2) == result

    @pytest.mark.parametrize(
        ('value1', 'value2', 'result'),
        [
            (-inf, inf, -inf),
            (inf, 3, inf),
            (inf, datetime(2000, 2, 2, tzinfo=UTC), inf),
            (3, inf, -inf),
            (3, -inf, inf),
            (-3.5, -inf, inf),
            (float('-inf'), inf, -inf),
            (float('inf'), -inf, inf),
        ],
    )
    def test_sub_operator(
        self,
        value1: object,
        value2: object,
        result: object,
    ) -> None:
        assert operator.sub(value1, value2) == result

    def test_sub_operator_with_invalid_arg(self) -> None:
        with pytest.raises(TypeError):
            inf - inf

    @pytest.mark.parametrize(
        'arg',
        [
            2,
            -3,
            3.6,
        ],
    )
    def test_rpow(self, arg: float) -> None:
        assert pow(arg, inf) == inf

    def test_div(self) -> None:
        assert inf / 2 == inf
        assert inf / -1 == -inf

    def test_pow(self) -> None:
        assert pow(inf, 3) == inf
        assert pow(inf, inf) == inf
        assert pow(inf, -inf) == 0.0

    def test_repr(self) -> None:
        assert repr(inf) == 'inf'

    def test_hashable(self) -> None:
        assert isinstance(hash(inf), int)
        assert hash(Infinity()) == hash(Infinity())
        # check against 10 other objects so random hash collisions are unlikely
        assert not all(hash(inf) == hash(x) for x in range(10))

    def test_hash_matches_float_infinity(self) -> None:
        assert hash(inf) == hash(float('inf'))
        assert hash(-inf) == hash(float('-inf'))
        assert hash(inf) != hash(-inf)
        assert len({inf, float('inf'), -inf, float('-inf')}) == 2
        by_value: dict[object, str] = {
            float('inf'): 'pos',
            float('-inf'): 'neg',
        }
        assert by_value[inf] == 'pos'
        assert by_value[-inf] == 'neg'


@pytest.mark.parametrize('value', [inf, -inf])
@pytest.mark.parametrize('zero', [0, 0.0, -0.0, Fraction(0)])
@pytest.mark.parametrize('op', [operator.truediv, operator.floordiv])
def test_division_by_zero_raises(
    value: Infinity,
    zero: object,
    op: BinaryOp,
) -> None:
    with pytest.raises(ZeroDivisionError):
        op(value, zero)


@pytest.mark.parametrize(
    ('left', 'right', 'op'),
    [
        (float('inf'), inf, operator.sub),
        (float('-inf'), -inf, operator.sub),
        (float('-inf'), inf, operator.add),
        (float('inf'), -inf, operator.add),
        (float('inf'), inf, operator.truediv),
        (float('-inf'), inf, operator.truediv),
        (float('inf'), -inf, operator.floordiv),
    ],
)
def test_indeterminate_with_float_infinity_raises(
    left: float,
    right: Infinity,
    op: BinaryOp,
) -> None:
    with pytest.raises(TypeError):
        op(left, right)


@pytest.mark.parametrize(
    ('left', 'right', 'op', 'expected'),
    [
        (float('inf'), inf, operator.add, inf),
        (float('-inf'), -inf, operator.add, -inf),
        (float('inf'), -inf, operator.mul, -inf),
        (float('-inf'), -inf, operator.mul, inf),
    ],
)
def test_determinate_with_float_infinity(
    left: float,
    right: Infinity,
    op: BinaryOp,
    expected: Infinity,
) -> None:
    result = op(left, right)
    assert isinstance(result, Infinity)
    assert result == expected


@pytest.mark.parametrize(
    ('base', 'exponent', 'expected'),
    [
        (inf, 3, inf),
        (inf, -3, 0.0),
        (inf, 0.5, inf),
        (inf, -0.5, 0.0),
        (inf, inf, inf),
        (inf, -inf, 0.0),
        (-inf, 3, -inf),
        (-inf, -3, -0.0),
        (-inf, 0.5, inf),
        (-inf, -0.5, 0.0),
        (-inf, inf, inf),
        (-inf, -inf, 0.0),
        (2, inf, inf),
        (2, -inf, 0.0),
        (-3, inf, inf),
        (-3, -inf, 0.0),
        (3.6, inf, inf),
        (3.6, -inf, 0.0),
        (0.5, inf, 0.0),
        (0.5, -inf, inf),
        (-0.5, inf, 0.0),
        (-0.5, -inf, inf),
        (0, inf, 0.0),
        (0, -inf, inf),
        (Fraction(1, 2), inf, 0.0),
    ],
)
def test_pow_follows_float_semantics(
    base: object,
    exponent: object,
    expected: 'float | Infinity',
) -> None:
    result = operator.pow(base, exponent)
    assert type(result) is type(expected)
    assert result == expected
    if isinstance(expected, float):
        assert isinstance(result, float)
        assert math.copysign(1, result) == math.copysign(1, expected)


@pytest.mark.parametrize(
    ('base', 'exponent'),
    [
        (inf, 'a'),
        (inf, None),
        ('a', inf),
        (None, -inf),
        (1j, inf),
        # Decimal is not a numbers.Real and does not mix with float.
        (Decimal('0.5'), inf),
        (inf, Decimal('0.5')),
    ],
)
def test_pow_with_non_real_raises_type_error(
    base: object,
    exponent: object,
) -> None:
    with pytest.raises(TypeError):
        operator.pow(base, exponent)
