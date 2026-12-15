"""All-in-one infinity value for Python. Can be compared to any object."""

import math
import numbers
import sys
from functools import total_ordering
from typing import TYPE_CHECKING, TypeVar

if TYPE_CHECKING:
    from typing_extensions import override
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
__version__ = '1.5'


# One method per supported operator.
# ruff: ignore[too-many-public-methods]
@total_ordering
class Infinity:
    """Positive or negative infinity, comparable with any object.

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

    def __gt__(self, other: object) -> bool:
        if self == other:
            return False
        return self.positive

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

    def __add__(self, other: object) -> 'Infinity':
        if is_infinite(other) and other != self:
            return NotImplemented
        return self

    def __radd__(self, other: object) -> 'Infinity':
        # float('-inf') + inf is indeterminate, like -inf + inf.
        if is_infinite(other) and other != self:
            return NotImplemented
        return self

    def __sub__(self, other: object) -> 'Infinity':
        if is_infinite(other) and other == self:
            return NotImplemented
        return self

    def __rsub__(self, other: object) -> 'Infinity':
        # float('inf') - inf is indeterminate, like inf - inf.
        if is_infinite(other) and other == self:
            return NotImplemented
        return -self

    # ruff: ignore[unused-self]
    def timetuple(self) -> tuple[()]:
        """Make ``datetime`` defer comparisons to this object.

        Returns:
            An empty tuple.

        """
        return ()

    def __abs__(self) -> 'Infinity':
        return type(self)()

    def __pos__(self) -> 'Infinity':
        return self

    def __truediv__(self, other: 'float | Infinity') -> 'Infinity':
        if is_infinite(other):
            return NotImplemented
        if other == 0:
            msg = 'division by zero'
            raise ZeroDivisionError(msg)

        return Infinity(
            (other > 0 and self.positive) or (other < 0 and not self.positive),
        )

    def __rtruediv__(self, other: object) -> int:
        # float('inf') / inf is indeterminate, like inf / inf.
        if is_infinite(other):
            return NotImplemented
        return 0

    @override
    def __format__(self, format_spec: str) -> str:
        return format(float(self), format_spec)

    @override
    def __repr__(self) -> str:
        return str(self)

    __floordiv__ = __truediv__
    __rfloordiv__ = __rtruediv__

    def __mul__(self, other: 'float | Infinity') -> 'Infinity':
        if other == 0:
            return NotImplemented
        return Infinity(
            (other > 0 and self.positive) or (other < 0 and not self.positive),
        )

    __rmul__ = __mul__

    def __pow__(self, other: object) -> 'float | Infinity':
        # inf ** 0 is indeterminate, so refuse it although float gives 1.0.
        if not isinstance(other, numbers.Real | Infinity) or other == 0:
            return NotImplemented
        return _from_float(float(self) ** float(other))

    def __rpow__(self, other: object) -> 'float | Infinity':
        # 1 ** inf and -1 ** inf are indeterminate, so refuse them
        # although float gives 1.0.
        if not isinstance(other, numbers.Real):
            return NotImplemented
        # A set would hash ``other``, which fails for unhashable values.
        # ruff: ignore[literal-membership]
        if other in (1, -1):
            return NotImplemented
        return _from_float(float(other) ** float(self))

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


def _from_float(value: float) -> 'float | Infinity':
    """Turn a float result into an ``Infinity`` if it is infinite.

    Returns:
        An ``Infinity`` for an infinite ``value``, otherwise ``value``.

    """
    return Infinity(value > 0) if math.isinf(value) else value
