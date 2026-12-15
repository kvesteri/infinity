Changelog
=========

Here you can see the full list of changes between each infinity release.


2.0 (2026-12-15)
----------------

This release modernises the package and makes arithmetic follow the rules
of Python's own numbers. It contains breaking changes.

Upgrading from 1.5
~~~~~~~~~~~~~~~~~~

- Python 3.11 or newer is required.
- Arithmetic with anything other than numbers, ``Infinity`` objects, dates
  and timedeltas now raises ``TypeError`` (``inf + 'a'`` used to return
  ``inf``).
- Finite arithmetic results are floats, or ``Decimal`` objects for
  ``Decimal`` operands: ``5 / inf`` is now ``0.0`` instead of ``0``.
- ``inf`` can no longer be changed in place, and ``timetuple()`` is gone.
- Code that relied on the wrong results listed under *Fixed* needs
  updating, for example ``3 - inf`` is now ``-inf``.

Breaking changes
~~~~~~~~~~~~~~~~

- Removed support for Python versions older than 3.11.
- Arithmetic only accepts real numbers (``int``, ``float``, ``Fraction``
  and other ``numbers.Real`` types), ``Decimal`` and ``Infinity`` objects,
  plus dates, datetimes and timedeltas for ``+`` and ``-``. Other operands,
  such as strings and ``None``, raise ``TypeError``; before,
  ``inf + 'a'`` returned ``inf`` and ``None / inf`` returned ``0``.
  Comparisons still work with any object.
- Arithmetic follows float arithmetic: ``5 / inf`` is ``0.0`` (was ``0``),
  ``-5 / inf`` is ``-0.0``, ``-5 // inf`` is ``-1.0``, ``inf // 2`` is
  ``nan`` and NaN operands give ``nan``. ``inf / 0`` raises
  ``ZeroDivisionError`` with float's message.
- With a ``Decimal`` operand, arithmetic follows ``Decimal`` arithmetic and
  the decimal context, as if ``inf`` were ``Decimal('Infinity')``: finite
  results are ``Decimal`` objects, such as ``Decimal(-1) // inf`` giving
  ``Decimal('-0')``, and ``inf / Decimal(0)`` is ``inf``.
- ``**`` follows float arithmetic: for example ``inf ** -3`` is ``0.0``,
  ``(-inf) ** 3`` is ``-inf`` and ``0.5 ** inf`` is ``0.0``. ``inf ** 0``
  and ``1 ** inf`` still raise ``TypeError``.
- Comparisons with NaN return ``False``, like they do for float infinity;
  before, ``inf > float('nan')`` was ``True``.
- ``Infinity`` is immutable: setting ``positive`` or other attributes
  raises ``AttributeError``, so the shared ``inf`` can't be changed in
  place. Pickles from earlier versions still load.
- ``hash(inf)`` and ``hash(-inf)`` now equal the hashes of
  ``float('inf')`` and ``float('-inf')``, so their values changed.
- Subtracting infinity from a date, datetime or timedelta gives ``-inf``
  (was ``inf``).
- Removed ``Infinity.timetuple()``, a Python 2 workaround that Python 3's
  ``datetime`` comparisons don't need.
- ``from infinity import *`` only imports ``Infinity``, ``inf`` and
  ``is_infinite``.

Added
~~~~~

- Support for Python 3.11 to 3.15 and PyPy.
- Type annotations, checked with mypy in strict mode, and a ``py.typed``
  marker so type checkers use them. infinity is now a package; imports are
  unchanged. Arithmetic operators are typed as returning
  ``float | Decimal | Infinity``.
- Format specifications, such as ``f'{inf:>6}'``, matching
  ``float('inf')``.

Fixed
~~~~~

- Subtraction with a number on the left: ``3 - inf`` is now ``-inf`` and
  ``3 - (-inf)`` is ``inf`` (both had the wrong sign).
- ``inf`` and ``float('inf')`` compare equal but hashed differently; they
  now work as the same set member or dict key.
- ``inf / 0`` and ``inf // 0`` returned ``-inf``; they now raise
  ``ZeroDivisionError``.
- Undefined operations with a float infinity on the left, such as
  ``float('inf') - inf``, ``float('-inf') + inf`` and
  ``float('inf') / inf``, returned a value; they now raise ``TypeError``,
  as ``inf - inf`` already did.
- ``Infinity(value)`` stores ``bool(value)``, so ``positive`` is always a
  ``bool``.
- Negating, pickling and copying a subclass of ``Infinity`` returns the
  subclass, like ``abs()`` already did.
- The README was missing from the source distribution; it is now included
  and used as the package description on PyPI.

Packaging
~~~~~~~~~

- Moved packaging metadata from ``setup.py`` to ``pyproject.toml``, with
  the ``BSD-3-Clause`` license expression.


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
