Changelog
=========

Here you can see the full list of changes between each infinity release.


Unreleased
----------

- Removed support for Python versions older than 3.11
- Added type annotations, checked with mypy in strict mode
- Fixed README missing from the source distribution, and use it as the
  package's long description
- Fixed ``**`` with infinity to follow float arithmetic: for example
  ``inf ** -3`` is ``0.0``, ``(-inf) ** 3`` is ``-inf`` and ``0.5 ** inf``
  is ``0.0``. Non-real operands such as strings and complex numbers now
  raise ``TypeError``
- Fixed subtraction with a number on the left: ``3 - inf`` is now ``-inf``
  and ``3 - (-inf)`` is ``inf`` (both had the wrong sign)
- Fixed ``hash(inf)`` to equal ``hash(float('inf'))``, as the two compare
  equal; they now work as the same set member or dict key
- Fixed ``inf / 0`` and ``inf // 0`` returning ``-inf``; they now raise
  ``ZeroDivisionError``
- Fixed undefined operations with a float infinity on the left, such as
  ``float('inf') - inf``, ``float('-inf') + inf`` and
  ``float('inf') / inf``, which returned a value; they now raise
  ``TypeError``, as ``inf - inf`` already did
- Ship type information: infinity is now a package with a ``py.typed``
  marker, so type checkers use its annotations. Imports are unchanged
- Moved packaging metadata from ``setup.py`` to ``pyproject.toml``, with
  the ``BSD-3-Clause`` license expression
- Made ``Infinity`` immutable: setting ``positive`` or other attributes now
  raises ``AttributeError``, so the shared ``inf`` can't be changed in
  place. Pickles from earlier versions still load
- Added format specification support, such as ``f'{inf:>6}'``, matching
  ``float('inf')``
- Added ``__all__``, so ``from infinity import *`` only imports
  ``Infinity``, ``inf`` and ``is_infinite``
- ``Infinity(value)`` now stores ``bool(value)``, so ``positive`` is always
  a ``bool``
- Negating, pickling and copying a subclass of ``Infinity`` now returns the
  subclass, like ``abs()`` already did
- Arithmetic now only accepts real numbers (``int``, ``float``,
  ``Fraction`` and other ``numbers.Real`` types), ``Decimal`` and
  ``Infinity`` objects, plus dates, datetimes and timedeltas for ``+`` and
  ``-``. Other operands, such as strings and ``None``, raise ``TypeError``;
  before, ``inf + 'a'`` returned ``inf`` and ``None / inf`` returned ``0``
- With a ``Decimal`` operand, arithmetic follows ``Decimal`` arithmetic and
  the decimal context, as if ``inf`` were ``Decimal('Infinity')``: finite
  results are ``Decimal`` objects, such as ``Decimal(-1) // inf`` giving
  ``Decimal('-0')``
- Addition, subtraction, multiplication and division now follow float
  arithmetic: ``5 / inf`` is ``0.0`` (was ``0``), ``-5 / inf`` is ``-0.0``,
  ``-5 // inf`` is ``-1.0``, ``inf // 2`` is ``nan`` and NaN operands give
  ``nan``. ``inf / 0`` raises ``ZeroDivisionError`` with float's message
- Comparisons with NaN now return ``False``, like they do for float
  infinity; before, ``inf > float('nan')`` was ``True``
- Removed ``Infinity.timetuple()``, a Python 2 workaround that Python 3's
  ``datetime`` comparisons don't need


1.5 (2020-06-03)
----------------

- Removed py27, py33 support


1.4 (2016-04-01)
----------------

- Added __hash__ method


1.3 (2014-01-10)
----------------

- Made __eq__ return True for inf == float('inf') and -inf == float('-inf')


1.2 (2014-01-09)
----------------

- Added support for __rdiv__, __radd__, __rsub__ and __rmul__ operators
- Added is_infinite utility function
- Added __repr__


1.1 (2014-01-06)
----------------

- Added __rpow__ implementation for infinity


1.0 (2014-01-05)
----------------

- Initial public release
