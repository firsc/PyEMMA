=============================================
This project is no longer actively maintained
=============================================

An alternative package reflecting most of PyEMMA's functionality is `deeptime <https://github.com/deeptime-ml/deeptime>`__.

=====================================
EMMA (Emma's Markov Model Algorithms)
=====================================

.. image:: https://img.shields.io/azure-devops/build/clonker/e16cf5d1-7827-4597-8bb5-b0f7577c73d1/6
   :target: https://dev.azure.com/clonker/pyemma/_build
.. image:: https://img.shields.io/pypi/v/pyemma.svg
   :target: https://pypi.python.org/pypi/pyemma
.. image:: https://anaconda.org/conda-forge/pyemma/badges/downloads.svg
   :target: https://anaconda.org/conda-forge/pyemma
.. image:: https://anaconda.org/conda-forge/pyemma/badges/installer/conda.svg
   :target: https://conda.anaconda.org/conda-forge
.. image:: https://img.shields.io/codecov/c/github/markovmodel/PyEMMA/devel.svg
   :target: https://codecov.io/gh/markovmodel/PyEMMA/branch/devel


What is it?
-----------
PyEMMA (EMMA = Emma's Markov Model Algorithms) is an open source
Python/C package for analysis of extensive molecular dynamics simulations.
In particular, it includes algorithms for estimation, validation and analysis
of:

  * Clustering and Featurization
  * Markov state models (MSMs)
  * Hidden Markov models (HMMs)
  * Multi-ensemble Markov models (MEMMs)
  * Time-lagged independent component analysis (TICA)
  * Transition Path Theory (TPT)

PyEMMA can be used from Jupyter (former IPython, recommended), or by
writing Python scripts. The docs, can be found at
`http://pyemma.org <http://www.pyemma.org/>`__.


Citation
--------
If you use PyEMMA in scientific work, please cite:

    M. K. Scherer, B. Trendelkamp-Schroer, F. Paul, G. Pérez-Hernández,
    M. Hoffmann, N. Plattner, C. Wehmeyer, J.-H. Prinz and F. Noé:
    PyEMMA 2: A Software Package for Estimation, Validation, and Analysis of Markov Models,
    J. Chem. Theory Comput. 11, 5525-5542 (2015)


Installation
------------
This fork requires Python 3.12 or newer and is installed with `uv <https://docs.astral.sh/uv/>`__.
The extensions are compiled during installation, so you also need ``git`` and a C/C++ compiler.
It has been tested on Linux (x86_64) only.

To add PyEMMA to a uv project::

   uv add git+https://github.com/firsc/PyEMMA

To install it into a virtual environment instead::

   uv venv --python 3.12
   uv pip install git+https://github.com/firsc/PyEMMA

To work on PyEMMA itself, run this in a clone of the repository (add ``--group test`` for the
test dependencies)::

   uv sync

To build the documentation, check out the submodules and run::

   uv run --group docs sphinx-build -b html doc/source doc/build/html

The ``pyemma`` packages on PyPI and conda-forge are the original upstream releases and do not
include the changes made in this fork.

Known limitation: current versions of mdtraj no longer support ``.binpos`` files, so PyEMMA
cannot read them.


Support and development
-----------------------
For bug reports/suggestions/complaints please file an issue on
`GitHub <http://github.com/markovmodel/PyEMMA>`__.

Or start a discussion on our mailing list: pyemma-users@lists.fu-berlin.de


External Libraries
------------------
* mdtraj (LGPLv3): https://mdtraj.org
* thermotools (LGLPv3): http://github.com/markovmodel/thermotools
