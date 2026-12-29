=================
Developer's Guide
=================

This fork is kept working on a best-effort basis. The upstream project is no longer maintained.

Setting up
==========

Clone the repository, including the tutorial notebooks if you want to build the documentation::

   git clone --recurse-submodules https://github.com/firsc/PyEMMA.git
   cd PyEMMA
   uv sync --group test

This installs PyEMMA in editable mode. Changes to Python files take effect immediately. After
changing C, C++ or Cython sources, rebuild the extensions::

   uv sync --group test --reinstall-package pyemma

Testing
=======

Run the test suite with::

   uv run --group test pytest pyemma

Some tests are known to fail: those which need ``.binpos`` support, and a few which assume the
behaviour of older library versions.

Documentation
=============

Every public function, class and module needs a docstring in
`NumPy style <https://numpydoc.readthedocs.io/en/latest/format.html>`__.

Build the HTML documentation with::

   uv run --group docs sphinx-build -b html doc/source doc/build/html

The result is in ``doc/build/html``. The tutorial notebooks are rendered without being executed.
