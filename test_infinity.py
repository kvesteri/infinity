import copy
import math
import operator
import pickle
from collections.abc import Callable
from datetime import date, datetime, timedelta, UTC
from decimal import Decimal, InvalidOperation, localcontext
from fractions import Fraction

import pytest

from infinity import inf, Infinity, is_infinite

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
    ],
)
def test_pow_with_non_real_raises_type_error(
    base: object,
    exponent: object,
) -> None:
    with pytest.raises(TypeError):
        operator.pow(base, exponent)


@pytest.mark.parametrize('value', [inf, -inf])
def test_cannot_change_in_place(value: Infinity) -> None:
    with pytest.raises(AttributeError):
        value.positive = False  # type: ignore[misc]
    with pytest.raises(AttributeError):
        value.other = 1  # type: ignore[attr-defined]
    assert inf.positive is True
    assert (-inf).positive is False


@pytest.mark.parametrize('value', [inf, -inf])
@pytest.mark.parametrize('protocol', range(pickle.HIGHEST_PROTOCOL + 1))
def test_pickle_round_trip(value: Infinity, protocol: int) -> None:
    restored = pickle.loads(pickle.dumps(value, protocol=protocol))
    assert isinstance(restored, Infinity)
    assert restored == value


@pytest.mark.parametrize(
    'data',
    [
        # Pickles of -inf made before Infinity used __slots__.
        (
            b'ccopy_reg\n_reconstructor\np0\n(cinfinity\nInfinity\np1\n'
            b'c__builtin__\nobject\np2\nNtp3\nRp4\n(dp5\nVpositive\np6\n'
            b'I00\nsb.'
        ),
        (
            b'\x80\x04\x95,\x00\x00\x00\x00\x00\x00\x00\x8c\x08infinity'
            b'\x94\x8c\x08Infinity\x94\x93\x94)\x81\x94}\x94\x8c\x08positive'
            b'\x94\x89sb.'
        ),
    ],
)
def test_unpickle_from_older_version(data: bytes) -> None:
    restored = pickle.loads(data)
    assert isinstance(restored, Infinity)
    assert restored == -inf


@pytest.mark.parametrize('value', [inf, -inf])
def test_copy(value: Infinity) -> None:
    assert copy.copy(value) == value
    assert copy.deepcopy(value) == value


@pytest.mark.parametrize(
    ('value', 'format_spec'),
    [
        (inf, ''),
        (-inf, ''),
        (inf, '>6'),
        (-inf, '<6'),
        (inf, '^9'),
        (inf, '+'),
        (inf, '.2f'),
        (-inf, '.3e'),
        (inf, 'F'),
    ],
)
def test_format_matches_float(value: Infinity, format_spec: str) -> None:
    assert format(value, format_spec) == format(float(value), format_spec)


def test_star_import_exports_public_api() -> None:
    namespace: dict[str, object] = {}
    exec('from infinity import *', namespace)  # ruff: ignore[exec]
    exported = {name for name in namespace if not name.startswith('__')}
    assert exported == {'Infinity', 'inf', 'is_infinite'}


@pytest.mark.parametrize(
    ('argument', 'expected'),
    [
        (True, inf),
        (False, -inf),
        (1, inf),
        (0, -inf),
        ('yes', inf),
        ('', -inf),
        (None, -inf),
    ],
)
def test_constructor_stores_bool(argument: object, expected: Infinity) -> None:
    value = Infinity(argument)  # type: ignore[arg-type]
    assert value == expected
    assert type(value.positive) is bool


class SubInfinity(Infinity):
    __slots__ = ()


@pytest.mark.parametrize(
    'make',
    [
        operator.neg,
        abs,
        copy.copy,
        copy.deepcopy,
        lambda value: pickle.loads(pickle.dumps(value)),
    ],
)
def test_subclass_is_preserved(make: Callable[[Infinity], object]) -> None:
    assert type(make(SubInfinity())) is SubInfinity


ARITHMETIC = [
    operator.add,
    operator.sub,
    operator.mul,
    operator.truediv,
    operator.floordiv,
    operator.pow,
]


@pytest.mark.parametrize('value', [inf, -inf])
@pytest.mark.parametrize('other', ['a', None, object(), [1]])
@pytest.mark.parametrize('op', ARITHMETIC)
def test_arithmetic_rejects_non_real(
    value: Infinity,
    other: object,
    op: BinaryOp,
) -> None:
    with pytest.raises(TypeError):
        op(value, other)
    with pytest.raises(TypeError):
        op(other, value)


@pytest.mark.parametrize(
    'other',
    [datetime(2000, 2, 2, tzinfo=UTC), date(2000, 2, 2), timedelta(days=1)],
)
def test_dates_and_timedeltas_add_and_subtract(other: object) -> None:
    assert inf + other == inf
    assert other + inf == inf
    assert inf - other == inf
    assert other - inf == -inf
    assert -inf + other == -inf
    assert other - -inf == inf


def _assert_same_float(result: object, expected: float) -> None:
    assert isinstance(result, float)
    if math.isnan(expected):
        assert math.isnan(result)
    else:
        assert result == expected
        assert math.copysign(1, result) == math.copysign(1, expected)


@pytest.mark.parametrize(
    ('left', 'right', 'op', 'expected'),
    [
        (5, inf, operator.truediv, 0.0),
        (-5, inf, operator.truediv, -0.0),
        (3, -inf, operator.truediv, -0.0),
        (0, -inf, operator.truediv, -0.0),
        (Fraction(1, 2), inf, operator.truediv, 0.0),
        (5, inf, operator.floordiv, 0.0),
        (-5, inf, operator.floordiv, -1.0),
        (5, -inf, operator.floordiv, -1.0),
        (inf, 2, operator.floordiv, float('nan')),
        (-inf, 2, operator.floordiv, float('nan')),
        (inf, float('nan'), operator.add, float('nan')),
        (float('nan'), -inf, operator.sub, float('nan')),
        (inf, float('nan'), operator.mul, float('nan')),
    ],
)
def test_finite_results_follow_float(
    left: object,
    right: object,
    op: BinaryOp,
    expected: float,
) -> None:
    _assert_same_float(op(left, right), expected)


@pytest.mark.parametrize(
    ('left', 'right', 'op', 'expected'),
    [
        (inf, 2, operator.truediv, inf),
        (inf, -0.5, operator.truediv, -inf),
        (-inf, Fraction(-1, 3), operator.truediv, inf),
        (inf, 3, operator.add, inf),
        (3, inf, operator.sub, -inf),
        (inf, Fraction(1, 2), operator.sub, inf),
        (-inf, -2, operator.mul, inf),
        (True, -inf, operator.mul, -inf),
    ],
)
def test_infinite_results_are_infinity(
    left: object,
    right: object,
    op: BinaryOp,
    expected: Infinity,
) -> None:
    result = op(left, right)
    assert isinstance(result, Infinity)
    assert result == expected


@pytest.mark.parametrize('value', [inf, -inf])
@pytest.mark.parametrize('nan', [float('nan'), Decimal('NaN')])
@pytest.mark.parametrize(
    'op',
    [operator.lt, operator.le, operator.gt, operator.ge],
)
def test_comparisons_with_nan_are_false(
    value: Infinity,
    nan: object,
    op: BinaryOp,
) -> None:
    assert op(value, nan) is False
    assert op(nan, value) is False


@pytest.mark.parametrize('other', [3, -2.5, None, 'a', Decimal(1), -inf])
def test_inf_orders_above_other_values(other: object) -> None:
    assert inf > other
    assert inf >= other
    assert not inf < other
    assert not inf <= other


@pytest.mark.parametrize('other', [3, -2.5, None, 'a', Decimal(1), inf])
def test_negative_inf_orders_below_other_values(other: object) -> None:
    assert -inf < other
    assert -inf <= other
    assert not -inf > other
    assert not -inf >= other


@pytest.mark.parametrize('value', [inf, -inf])
def test_ordering_against_equal_infinity(value: Infinity) -> None:
    same = float(value)
    assert value <= same
    assert value >= same
    assert not value < same
    assert not value > same


def test_timetuple_is_removed() -> None:
    assert not hasattr(inf, 'timetuple')


@pytest.mark.parametrize(
    ('left', 'right', 'op', 'expected'),
    [
        (Decimal('1.0'), inf, operator.truediv, Decimal(0)),
        (Decimal(-1), inf, operator.truediv, Decimal('-0')),
        (Decimal(1), -inf, operator.truediv, Decimal('-0')),
        (Decimal(1), inf, operator.floordiv, Decimal(0)),
        (Decimal(-1), inf, operator.floordiv, Decimal('-0')),
        (Decimal('0.5'), inf, operator.pow, Decimal(0)),
        (inf, Decimal(-3), operator.pow, Decimal(0)),
        (-inf, Decimal(-3), operator.pow, Decimal('-0')),
    ],
)
def test_decimal_finite_results_are_decimal(
    left: object,
    right: object,
    op: BinaryOp,
    expected: Decimal,
) -> None:
    result = op(left, right)
    assert isinstance(result, Decimal)
    assert result == expected
    assert result.is_signed() == expected.is_signed()


@pytest.mark.parametrize(
    ('left', 'right', 'op', 'expected'),
    [
        (inf, Decimal(1), operator.add, inf),
        (Decimal(1), -inf, operator.add, -inf),
        (Decimal(1), inf, operator.sub, -inf),
        (inf, Decimal('-2.5'), operator.mul, -inf),
        (-inf, Decimal(2), operator.truediv, -inf),
        (inf, Decimal(0), operator.truediv, inf),
        (inf, Decimal(2), operator.floordiv, inf),
        (Decimal(2), inf, operator.pow, inf),
        (-inf, Decimal(3), operator.pow, -inf),
        (inf, Decimal('Infinity'), operator.add, inf),
    ],
)
def test_decimal_infinite_results_are_infinity(
    left: object,
    right: object,
    op: BinaryOp,
    expected: Infinity,
) -> None:
    result = op(left, right)
    assert isinstance(result, Infinity)
    assert result == expected


@pytest.mark.parametrize(
    ('left', 'right', 'op'),
    [
        (inf, Decimal('Infinity'), operator.sub),
        (Decimal('-Infinity'), inf, operator.add),
        (inf, Decimal(0), operator.mul),
        (inf, Decimal('Infinity'), operator.truediv),
        (Decimal('Infinity'), -inf, operator.floordiv),
        (inf, Decimal(0), operator.pow),
        (Decimal(1), inf, operator.pow),
        (Decimal(-1), -inf, operator.pow),
    ],
)
def test_decimal_undefined_raises_type_error(
    left: object,
    right: object,
    op: BinaryOp,
) -> None:
    with pytest.raises(TypeError):
        op(left, right)


@pytest.mark.parametrize('value', [inf, -inf])
@pytest.mark.parametrize('op', ARITHMETIC)
def test_decimal_nan_operand_gives_nan(value: Infinity, op: BinaryOp) -> None:
    for result in (op(value, Decimal('NaN')), op(Decimal('NaN'), value)):
        assert isinstance(result, Decimal)
        assert result.is_qnan()


@pytest.mark.parametrize('value', [inf, -inf])
@pytest.mark.parametrize('nan', [float('nan'), Decimal('NaN')])
def test_nan_is_not_equal_or_infinite(value: Infinity, nan: object) -> None:
    assert (value == nan) is False
    assert (nan == value) is False
    assert (value != nan) is True
    assert (nan != value) is True
    assert is_infinite(nan) is False


@pytest.mark.parametrize('value', [inf, -inf])
@pytest.mark.parametrize('op', ARITHMETIC)
def test_decimal_signaling_nan_arithmetic_signals(
    value: Infinity,
    op: BinaryOp,
) -> None:
    with pytest.raises(InvalidOperation):
        op(value, Decimal('sNaN'))
    with pytest.raises(InvalidOperation):
        op(Decimal('sNaN'), value)


@pytest.mark.parametrize('value', [inf, -inf])
@pytest.mark.parametrize('op', [operator.eq, operator.ne])
def test_decimal_signaling_nan_equality_signals(
    value: Infinity,
    op: BinaryOp,
) -> None:
    # As in Python itself: Decimal('sNaN') == 1 raises InvalidOperation.
    with pytest.raises(InvalidOperation):
        op(value, Decimal('sNaN'))
    with pytest.raises(InvalidOperation):
        op(Decimal('sNaN'), value)
    with pytest.raises(InvalidOperation):
        is_infinite(Decimal('sNaN'))


@pytest.mark.parametrize('value', [inf, -inf])
@pytest.mark.parametrize(
    'op',
    [operator.lt, operator.le, operator.gt, operator.ge],
)
def test_decimal_signaling_nan_ordering_is_false(
    value: Infinity,
    op: BinaryOp,
) -> None:
    assert op(value, Decimal('sNaN')) is False
    assert op(Decimal('sNaN'), value) is False


def test_decimal_follows_decimal_context() -> None:
    with pytest.raises(InvalidOperation):
        Decimal(-2) ** inf
    with localcontext() as context:
        context.traps[InvalidOperation] = False
        result = Decimal(-2) ** inf
    assert isinstance(result, Decimal)
    assert result.is_nan()
