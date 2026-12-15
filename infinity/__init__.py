"""All-in-one infinity value for Python. Can be compared to any object."""

import math
import numbers
import operator
import sys
from datetime import date, timedelta
from decimal import Decimal
from typing import Protocol, TYPE_CHECKING, TypeAlias, TypeVar

if TYPE_CHECKING:
    from typing_extensions import override, TypeIs
elif sys.version_info >= (3, 12):  # pragma: no cover - version dependent
    from typing import override
else:  # pragma: no cover - version dependent
    _T = TypeVar('_T')

    def override(func: _T, /) -> _T:
        """Stand in for ``typing.override``, which needs Python 3.12.

        Returns:
            ``func``, unchanged.

        """
        return func


__all__ = ['Infinity', 'inf', 'is_infinite']
__version__ = '2.0'

_Number = TypeVar('_Number', float, Decimal)


class _BinaryOp(Protocol):
    def __call__(self, left: _Number, right: _Number, /) -> _Number: ...


_Operand: TypeAlias = 'numbers.Real | Decimal | Infinity'
_Result: TypeAlias = 'float | Decimal | Infinity'


# One method per supported operator.
# ruff: ignore[too-many-public-methods]
class Infinity:
    """Positive or negative infinity, comparable with any object.

    Arithmetic accepts real numbers, ``Decimal`` and other ``Infinity``
    objects, plus dates and timedeltas for ``+`` and ``-``. It follows
    ``Decimal`` arithmetic for ``Decimal`` operands and float arithmetic
    otherwise: infinite results are ``Infinity`` objects, finite ones are
    floats or ``Decimal`` objects.

    Instances are immutable: ``inf`` is shared, so changing it in place
    would change it for every user.
    """

    __slots__ = ('_positive',)

    def __init__(
        self,
        # Positional for backwards compatibility: Infinity(False).
        # ruff: ignore[boolean-annotated-positional-parameter]
        # ruff: ignore[boolean-positional-parameter-default]
        positive: bool = True,
    ) -> None:
        """Create positive infinity, or negative if ``positive`` is false."""
        self._positive = bool(positive)

    @property
    def positive(self) -> bool:
        """Whether this is positive infinity."""
        return self._positive

    @override
    def __reduce__(self) -> tuple[type['Infinity'], tuple[bool]]:
        return (type(self), (self._positive,))

    def __setstate__(self, state: dict[str, bool]) -> None:
        # Pickles made before ``__slots__`` store ``{'positive': ...}``.
        self._positive = state['positive']

    def __neg__(self) -> 'Infinity':
        return type(self)(not self.positive)

    def __lt__(self, other: object) -> bool:
        if _is_nan(other) or self == other:
            return False
        return not self.positive

    def __le__(self, other: object) -> bool:
        if _is_nan(other):
            return False
        return not self.positive or self == other

    def __gt__(self, other: object) -> bool:
        if _is_nan(other) or self == other:
            return False
        return self.positive

    def __ge__(self, other: object) -> bool:
        if _is_nan(other):
            return False
        return self.positive or self == other

    @override
    def __eq__(self, other: object) -> bool:
        return (
            (
                isinstance(other, self.__class__)
                and other.positive == self.positive
            )
            or (self.positive and other == float('inf'))
            or (not self.positive and other == float('-inf'))
        )

    @override
    def __ne__(self, other: object) -> bool:
        return not (self == other)

    def __bool__(self) -> bool:
        return True

    @override
    def __str__(self) -> str:
        return '%sinf' % ('' if self.positive else '-')

    def __float__(self) -> float:
        return float(str(self))

    def __add__(self, other: object) -> '_Result':
        if isinstance(other, date | timedelta):
            return self
        # inf + -inf is indeterminate, so refuse it although float gives nan.
        if not _is_operand(other) or (is_infinite(other) and other != self):
            return NotImplemented
        return self._calculate(other, operator.add)

    __radd__ = __add__

    def __sub__(self, other: object) -> '_Result':
        if isinstance(other, date | timedelta):
            return self
        # inf - inf is indeterminate, so refuse it although float gives nan.
        if not _is_operand(other) or (is_infinite(other) and other == self):
            return NotImplemented
        return self._calculate(other, operator.sub)

    def __rsub__(self, other: object) -> '_Result':
        if isinstance(other, date | timedelta):
            return -self
        if not _is_operand(other) or (is_infinite(other) and other == self):
            return NotImplemented
        return self._calculate(other, operator.sub, reflected=True)

    def _calculate(
        self,
        other: '_Operand',
        op: '_BinaryOp',
        *,
        reflected: bool = False,
    ) -> '_Result':
        """Apply ``op`` like the infinity of ``other``'s type would.

        ``Decimal`` operands use ``Decimal('Infinity')``, which follows
        ``Decimal`` arithmetic and context; others use ``float('inf')``.

        Returns:
            The result, as an ``Infinity`` object if it is infinite.

        """
        if isinstance(other, Decimal):
            infinity = Decimal('Infinity' if self.positive else '-Infinity')
            if reflected:
                return _from_number(op(other, infinity))
            return _from_number(op(infinity, other))
        if reflected:
            return _from_number(op(float(other), float(self)))
        return _from_number(op(float(self), float(other)))

    def __abs__(self) -> 'Infinity':
        return type(self)()

    def __pos__(self) -> 'Infinity':
        return self

    def __truediv__(self, other: object) -> '_Result':
        # inf / inf is indeterminate, so refuse it although float gives nan.
        if not _is_operand(other) or is_infinite(other):
            return NotImplemented
        return self._calculate(other, operator.truediv)

    def __rtruediv__(self, other: object) -> '_Result':
        if not _is_operand(other) or is_infinite(other):
            return NotImplemented
        return self._calculate(other, operator.truediv, reflected=True)

    def __floordiv__(self, other: object) -> '_Result':
        if not _is_operand(other) or is_infinite(other):
            return NotImplemented
        return self._calculate(other, operator.floordiv)

    def __rfloordiv__(self, other: object) -> '_Result':
        if not _is_operand(other) or is_infinite(other):
            return NotImplemented
        return self._calculate(other, operator.floordiv, reflected=True)

    @override
    def __format__(self, format_spec: str) -> str:
        return format(float(self), format_spec)

    @override
    def __repr__(self) -> str:
        return str(self)

    def __mul__(self, other: object) -> '_Result':
        # inf * 0 is indeterminate, so refuse it although float gives nan.
        if not _is_operand(other) or other == 0:
            return NotImplemented
        return self._calculate(other, operator.mul)

    __rmul__ = __mul__

    def __pow__(self, other: object) -> '_Result':
        # inf ** 0 is indeterminate, so refuse it although float gives 1.0.
        if not _is_operand(other) or other == 0:
            return NotImplemented
        return self._calculate(other, operator.pow)

    def __rpow__(self, other: object) -> '_Result':
        # 1 ** inf and -1 ** inf are indeterminate, so refuse them
        # although float gives 1.0.
        if not isinstance(other, numbers.Real | Decimal):
            return NotImplemented
        # A set would hash ``other``, which fails for unhashable values.
        # ruff: ignore[literal-membership]
        if other in (1, -1):
            return NotImplemented
        return self._calculate(other, operator.pow, reflected=True)

    @override
    def __hash__(self) -> int:
        # Equal to float('inf') or float('-inf'), so hash like them.
        return hash(float(self))


inf = Infinity()


def is_infinite(value: object) -> bool:
    """Check whether ``value`` equals positive or negative infinity.

    Returns:
        True if ``value`` is infinite.

    """
    # A set would hash ``value``, which fails for unhashable values.
    return value in (inf, -inf)  # ruff: ignore[literal-membership]


def _from_number(value: float | Decimal) -> '_Result':
    """Turn an infinite result into an ``Infinity`` object.

    Returns:
        An ``Infinity`` for an infinite ``value``, otherwise ``value``.

    """
    if isinstance(value, Decimal):
        infinite = value.is_infinite()
    else:
        infinite = math.isinf(value)
    return Infinity(value > 0) if infinite else value


def _is_operand(value: object) -> 'TypeIs[_Operand]':
    """Check whether arithmetic with infinity accepts ``value``.

    Returns:
        True for real numbers, ``Decimal`` and ``Infinity`` objects.

    """
    return isinstance(value, numbers.Real | Decimal | Infinity)


def _is_nan(value: object) -> bool:
    """Check whether ``value`` is a NaN, which compares false to anything.

    Returns:
        True if ``value`` is a float or ``Decimal`` NaN.

    """
    if isinstance(value, Decimal):
        return value.is_nan()
    return isinstance(value, numbers.Real) and math.isnan(value)
