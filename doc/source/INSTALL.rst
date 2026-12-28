
.. _ref_install:

============
Installation
============

This fork requires Python 3.12 or newer and is installed with `uv <https://docs.astral.sh/uv/>`__.
The extensions are compiled during installation, so you also need ``git`` and a C/C++ compiler.
It has been tested on Linux (x86_64) only.

To add PyEMMA to a uv project::

   uv add git+https://github.com/firsc/PyEMMA

To install it into a virtual environment instead::

   uv venv --python 3.12
   uv pip install git+https://github.com/firsc/PyEMMA

The ``pyemma`` packages on PyPI and conda-forge are the original upstream releases and do not
include the changes made in this fork.

Known limitations
=================

* Current versions of mdtraj no longer support ``.binpos`` files, so PyEMMA cannot read them.
* For models estimated with ``sparse=True``, the transition matrix is a SciPy sparse array, so ``*``
  multiplies element by element. Use ``@`` for a matrix product.

For Developers
==============

See the :doc:`DEVELOPMENT` guide.
