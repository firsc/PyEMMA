Building the documentation
==========================

Run this from the root of the repository, with the submodules checked out::

   uv run --group docs sphinx-build -b html doc/source doc/build/html
