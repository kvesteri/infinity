import sys
from functools import total_ordering
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing_extensions import override
elif sys.version_info >= (3, 12):
    from typing import override
else:
    def override(func):
        return func


__version__ = '1.5'


@total_ordering
class Infinity:
    def __init__(self, positive: bool = True) -> None:
        self.positive = positive

    def __neg__(self) -> 'Infinity':
        return Infinity(not self.positive)

    def __gt__(self, other: object) -> bool:
        if self == other:
            return False
        return self.positive

    @override
    def __eq__(self, other: object) -> bool:
        return (
            (
                isinstance(other, self.__class__) and
                other.positive == self.positive
            ) or (
                self.positive and other == float('inf')
            ) or (
                not self.positive and other == float('-inf')
            )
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
        return self

    def __sub__(self, other: object) -> 'Infinity':
        if is_infinite(other) and other == self:
            return NotImplemented
        return self

    def __rsub__(self, other: object) -> 'Infinity':
        return self

    def timetuple(self) -> tuple[()]:
        return ()

    def __abs__(self) -> 'Infinity':
        return self.__class__()

    def __pos__(self) -> 'Infinity':
        return self

    def __truediv__(self, other: 'float | Infinity') -> 'Infinity':
        if is_infinite(other):
            return NotImplemented

        return Infinity(
            other > 0 and self.positive or other < 0 and not self.positive
        )

    def __rtruediv__(self, other: object) -> int:
        return 0

    @override
    def __repr__(self) -> str:
        return str(self)

    __floordiv__ = __truediv__
    __rfloordiv__ = __rtruediv__

    def __mul__(self, other: 'float | Infinity') -> 'Infinity':
        if other == 0:
            return NotImplemented
        return Infinity(
            other > 0 and self.positive or other < 0 and not self.positive
        )

    __rmul__ = __mul__

    def __pow__(self, other: object) -> 'float | Infinity':
        if other == 0:
            return NotImplemented
        elif other == -self:
            return -0.0 if not self.positive else 0.0
        else:
            return Infinity()

    def __rpow__(self, other: object) -> 'float | Infinity':
        if other in (1, -1):
            return NotImplemented
        elif other == -self:
            return -0.0 if not self.positive else 0.0
        else:
            return Infinity()

    @override
    def __hash__(self) -> int:
        return (self.__class__, self.positive).__hash__()


inf = Infinity()


def is_infinite(value: object) -> bool:
    return value == inf or value == -inf
