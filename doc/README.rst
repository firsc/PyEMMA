Building the documentation
==========================

Run this from the root of the repository, with the submodules checked out::

   uv run --group docs sphinx-build -b html doc/source doc/build/html

This shows the tutorial notebooks without results. To include them, execute the
notebooks on a copy of the sources first and build from that copy::

   uv run --group docs --group tutorials python doc/run_tutorials.py doc/build/tutorials
   uv run --group docs sphinx-build -b html doc/build/tutorials/source doc/build/html

``run_tutorials.py`` applies ``doc/tutorials.patch`` to the copied notebooks. Their
input data has to be in ``doc/source/tutorials/notebooks/data``, or be downloadable by
``mdshare``. The data files are not part of this repository.
