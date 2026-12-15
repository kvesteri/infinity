infinity
========

|Build Status| |Version Status| |Downloads|

All-in-one infinity value for Python. Can be compared to any object.


Why?
----

* Python has ``float('inf')`` and ``float('-inf')``. However these simply
  represent floating point infinity values. I wanted to create a class which can
  be compared to any comparable object.

* Writing ``float('inf')`` is clumsy compared to just ``inf``

* ``pow(1, float('inf'))`` returns 1 whereas `it should be undefined`_. In
  infinity this operation raises ``TypeError``.

* `When would you use Infinity`_?

.. _it should be undefined:
   https://math.stackexchange.com/questions/319764
   /1-to-the-power-of-infinity-why-is-it-indeterminate

.. _When would you use Infinity:
   https://stackoverflow.com/questions/382603/when-would-you-use-infinity

Installation
------------


Simply grab the package from pypi::


    pip install infinity


Supported python versions:

* Python 3.11
* Python 3.12
* Python 3.13
* Python 3.14
* Python 3.15
* PyPy


Positive and negative infinity
------------------------------

``inf`` is positive infinity and ``-inf`` negative infinity. Both are
instances of the ``Infinity`` class, which you can also create directly:


.. code-block:: python

    >>> from infinity import Infinity, inf

    >>> Infinity()
    inf
    >>> Infinity(False)
    -inf
    >>> Infinity(False) == -inf
    True
    >>> inf.positive, (-inf).positive
    (True, False)

Infinity objects are immutable, so the shared ``inf`` can't be changed by
accident:

.. code-block:: python

    >>> inf.positive = False  # doctest: +IGNORE_EXCEPTION_DETAIL
    Traceback (most recent call last):
        ...
    AttributeError: property 'positive' of 'Infinity' object has no setter


Object comparison
-----------------

The ``Infinity`` class supports rich comparison methods. ``inf`` is greater
and ``-inf`` smaller than any other object:


.. code-block:: python

    >>> from datetime import datetime

    >>> 3 < inf
    True
    >>> datetime(2000, 2, 2) < inf
    True
    >>> None < inf
    True
    >>> 'abc' > -inf
    True
    >>> -inf < inf
    True
    >>> inf == inf
    True
    >>> -inf == -inf
    True
    >>> sorted([3, inf, -inf, 1.5])
    [-inf, 1.5, 3, inf]

Like float infinity, ``inf`` is neither greater nor smaller than NaN:

.. code-block:: python

    >>> inf > float('nan')
    False
    >>> -inf < float('nan')
    False


Working with float infinity
---------------------------

``inf`` and ``-inf`` are equal to ``float('inf')`` and ``float('-inf')``, and
hash the same, so they can be used interchangeably as set members and
dictionary keys:


.. code-block:: python

    >>> import math

    >>> inf == float('inf')
    True
    >>> -inf == float('-inf')
    True
    >>> len({inf, float('inf')})
    1
    >>> {float('inf'): 'top'}[inf]
    'top'
    >>> math.isinf(inf)
    True


Arithmetic operators
--------------------


It also supports arithmetic operators. They follow Python's float
arithmetic: infinite results are ``Infinity`` objects and finite results are
floats:

.. code-block:: python

    >>> inf + inf
    inf
    >>> -inf - inf
    -inf

    >>> inf + 3
    inf
    >>> 3 - inf
    -inf

    >>> inf * -2
    -inf
    >>> -inf * -inf
    inf
    >>> inf / 2
    inf
    >>> 5 / inf
    0.0
    >>> 3 / -inf
    -0.0
    >>> -5 // inf
    -1.0
    >>> inf // 2
    nan

    >>> pow(inf, 0.5)
    inf
    >>> inf ** -3
    0.0
    >>> (-inf) ** 3
    -inf
    >>> 2 ** inf
    inf
    >>> 0.5 ** inf
    0.0

Arithmetic works with real numbers (``int``, ``float``, ``Fraction`` and
other ``numbers.Real`` types), ``Decimal`` and other ``Infinity`` objects.
Adding or subtracting a date, datetime or timedelta also works:

.. code-block:: python

    >>> inf + datetime(2000, 2, 2)
    inf
    >>> datetime(2000, 2, 2) - inf
    -inf

With a ``Decimal`` operand, ``inf`` acts as ``Decimal('Infinity')``, so the
result follows ``Decimal`` arithmetic and the current decimal context, and
finite results are ``Decimal`` objects. ``Decimal('Infinity')`` is also
equal to ``inf``:

.. code-block:: python

    >>> from decimal import Decimal

    >>> Decimal(-1) / inf
    Decimal('-0E-1000026')
    >>> Decimal(-1) // inf
    Decimal('-0')
    >>> inf * Decimal('2.5')
    inf
    >>> Decimal('Infinity') == inf
    True

Other operands, such as strings and ``None``, raise ``TypeError``:

.. code-block:: python

    >>> inf + 'abc'  # doctest: +IGNORE_EXCEPTION_DETAIL
    Traceback (most recent call last):
        ...
    TypeError: unsupported operand type(s) for +: 'Infinity' and 'str'

Operations whose result is undefined raise ``TypeError`` exceptions, also when
one of the operands is a float infinity:

.. code-block:: python

    >>> inf - inf
    Traceback (most recent call last):
        ...
    TypeError: unsupported operand type(s) for -: 'Infinity' and 'Infinity'

    >>> -inf + inf
    Traceback (most recent call last):
        ...
    TypeError: unsupported operand type(s) for +: 'Infinity' and 'Infinity'

    >>> float('inf') - inf  # doctest: +IGNORE_EXCEPTION_DETAIL
    Traceback (most recent call last):
        ...
    TypeError: unsupported operand type(s) for -: 'float' and 'Infinity'

    >>> inf / inf  # doctest: +IGNORE_EXCEPTION_DETAIL
    Traceback (most recent call last):
        ...
    TypeError: unsupported operand type(s) for /: 'Infinity' and 'Infinity'

    >>> inf * 0
    Traceback (most recent call last):
        ...
    TypeError: unsupported operand type(s) for *: 'Infinity' and 'int'

    >>> pow(inf, 0)  # doctest: +IGNORE_EXCEPTION_DETAIL
    Traceback (most recent call last):
        ...
    TypeError: unsupported operand type(s) for ** or pow(): 'Infinity' and 'int'

    >>> pow(1, inf)  # doctest: +IGNORE_EXCEPTION_DETAIL
    Traceback (most recent call last):
        ...
    TypeError: unsupported operand type(s) for ** or pow(): 'int' and 'Infinity'

Dividing infinity by zero raises ``ZeroDivisionError``, like it does for
numbers:

.. code-block:: python

    >>> inf / 0  # doctest: +IGNORE_EXCEPTION_DETAIL
    Traceback (most recent call last):
        ...
    ZeroDivisionError: float division by zero


Checking for infinity
---------------------

``is_infinite`` tells whether a value is positive or negative infinity,
including float infinities:

.. code-block:: python

    >>> from infinity import is_infinite

    >>> is_infinite(inf)
    True
    >>> is_infinite(float('-inf'))
    True
    >>> is_infinite(10 ** 100)
    False


Type coercion
-------------

Infinity objects can be coerced to various types:


.. code-block:: python

    >>> float(inf) == float('inf')
    True
    >>> float(-inf) == float('-inf')
    True
    >>> str(inf)
    'inf'
    >>> str(-inf)
    '-inf'
    >>> bool(inf)
    True
    >>> bool(-inf)
    True

Format specifications work like they do for ``float('inf')``:

.. code-block:: python

    >>> f'{inf:>6}|{-inf:<6}|{inf:.2f}'
    '   inf|-inf  |inf'


Development
-----------

Install the package in editable mode with its test dependencies, then run
the tests (with the 100% coverage check), linter, formatter and type
checker that CI runs::

    pip install -e ".[test]" -r requirements-dev.txt
    pytest --cov
    ruff check .
    ruff format --check .
    mypy


.. |Build Status| image:: https://github.com/kvesteri/infinity/actions/workflows/ci.yml/badge.svg?branch=master
   :target: https://github.com/kvesteri/infinity/actions/workflows/ci.yml
.. |Version Status| image:: https://img.shields.io/pypi/v/infinity.svg
   :target: https://pypi.org/project/infinity/
.. |Downloads| image:: https://img.shields.io/pypi/dm/infinity.svg
   :target: https://pypi.org/project/infinity/
