"""Packaging configuration for infinity."""

import re
from pathlib import Path

from setuptools import find_packages, setup

HERE = Path(__file__).resolve().parent


def get_version() -> str:
    """Read ``__version__`` from infinity.py.

    Returns:
        The version string.

    Raises:
        RuntimeError: If infinity.py has no ``__version__`` line.

    """
    contents = (HERE / 'infinity.py').read_text(encoding='utf-8')
    pattern = r"^__version__ = '(.*?)'$"
    match = re.search(pattern, contents, re.MULTILINE)
    if match is None:
        msg = 'Unable to find version string.'
        raise RuntimeError(msg)
    return match.group(1)


extras_require = {
    'test': [
        'pytest>=2.2.3',
        'Pygments>=1.2',
    ],
}


setup(
    name='infinity',
    version=get_version(),
    url='https://github.com/kvesteri/infinity',
    license='BSD',
    author='Konsta Vesterinen',
    author_email='konsta@fastmonkeys.com',
    description=(
        'All-in-one infinity value for Python. Can be compared to any object.'
    ),
    long_description=(HERE / 'README.rst').read_text(encoding='utf-8'),
    long_description_content_type='text/x-rst',
    packages=find_packages('.'),
    py_modules=['infinity'],
    zip_safe=False,
    include_package_data=True,
    platforms='any',
    dependency_links=[],
    python_requires='>=3.11',
    extras_require=extras_require,
    classifiers=[
        'Environment :: Web Environment',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: BSD License',
        'Operating System :: OS Independent',
        'Programming Language :: Python',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3 :: Only',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Programming Language :: Python :: 3.13',
        'Programming Language :: Python :: 3.14',
        'Programming Language :: Python :: 3.15',
        'Programming Language :: Python :: Implementation :: CPython',
        'Programming Language :: Python :: Implementation :: PyPy',
        'Topic :: Internet :: WWW/HTTP :: Dynamic Content',
        'Topic :: Software Development :: Libraries :: Python Modules',
    ],
)
