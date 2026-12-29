#!/usr/bin/env python
"""Execute the tutorial notebooks on a copy of the documentation sources.

The notebooks live in a git submodule of an upstream repository, so the changes
they need are kept in ``doc/tutorials.patch``. This script copies ``doc/source``
to ``OUTDIR/source``, applies the patch to the copy and runs the notebooks
there. Nothing in the checkout is modified. Run from the repository root::

    uv run --group docs --group tutorials python doc/run_tutorials.py OUTDIR
    uv run --group docs sphinx-build -b html OUTDIR/source OUTDIR/html

The notebooks expect their input files in ``tutorials/notebooks/data``; files
which are missing there are downloaded by ``mdshare``.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import nbformat
from nbclient import NotebookClient

DOC = Path(__file__).resolve().parent
NOTEBOOKS = Path('tutorials', 'notebooks')
WIDGET_MIME = 'application/vnd.jupyter.widget-view+json'


def prepare(outdir):
    source = outdir / 'source'
    if source.exists():
        sys.exit(f'{source} already exists, remove it or choose another directory')
    shutil.copytree(DOC / 'source', source,
                    ignore=shutil.ignore_patterns('.ipynb_checkpoints', '__pycache__', '.git'))
    patch = DOC / 'tutorials.patch'
    if patch.exists():
        subprocess.run(['patch', '-p1', '--forward', '--no-backup-if-mismatch',
                        '-d', str(source / NOTEBOOKS), '-i', str(patch)], check=True)
    return source / NOTEBOOKS


def scrubber(outdir):
    """Returns a function which removes local paths from a string."""
    replacements = {
        str(outdir): '.',
        sys.prefix: '<python-env>',
        sys.base_prefix: '<python>',
        str(DOC.parent): '<pyemma>',
        str(Path.home()): '~',
    }
    # IPython tracebacks abbreviate the home directory
    for path, placeholder in list(replacements.items()):
        if Path(path).is_relative_to(Path.home()) and Path(path) != Path.home():
            replacements[f'~/{Path(path).relative_to(Path.home())}'] = placeholder
    ordered = sorted(replacements.items(), key=lambda item: len(item[0]), reverse=True)
    # the temporary files which the kernel compiles the cells from
    cell_file = re.compile(re.escape(tempfile.gettempdir()) + r'/ipykernel_\d+/\d+\.py')

    def scrub(value):
        if isinstance(value, str):
            value = cell_file.sub('<cell>', value)
            for old, new in ordered:
                value = value.replace(old, new)
            return value
        if isinstance(value, list):
            return [scrub(item) for item in value]
        if isinstance(value, dict):
            return {key: scrub(item) for key, item in value.items()}
        return value

    return scrub


def collapse_repeated_warnings(outputs):
    """Merges the stderr outputs of a cell and drops messages which occur again.

    PyEMMA repeats its deprecation warnings on every call, which would bury the results.
    """
    merged = None
    result = []
    for output in outputs:
        if output.output_type == 'stream' and output.name == 'stderr':
            if merged is None:
                merged = output
                result.append(output)
            else:
                merged.text += output.text
        else:
            result.append(output)
    if merged is not None:
        # a message is a line together with the indented lines following it
        messages = re.split(r'(?m)^(?=\S)', merged.text)
        merged.text = ''.join(dict.fromkeys(messages))
    return result


def execute(path, scrub):
    """Runs one notebook in place and returns a list of (cell index, error) tuples."""
    nb = nbformat.read(path, as_version=4)
    client = NotebookClient(nb, timeout=3600, allow_errors=True, store_widget_state=False,
                            resources={'metadata': {'path': str(path.parent)}})
    errors = []
    with client.setup_kernel():
        for index, cell in enumerate(nb.cells):
            # unsolved exercise stubs, which conf.py removes from the rendered pages
            if cell.cell_type != 'code' or cell.metadata.get('solution2_first', False):
                continue
            client.execute_cell(cell, index)
            # interactive widgets do not work in a static page
            cell.outputs = [output for output in cell.outputs
                            if WIDGET_MIME not in output.get('data', {})]
            for output in cell.outputs:
                # upstream marks cells which are meant to raise with "skip"
                if output.output_type == 'error' and not cell.metadata.get('skip', False):
                    errors.append((index, f'{output.ename}: {output.evalue}'))
                for key in ('text', 'data', 'evalue', 'traceback'):
                    if key in output:
                        output[key] = scrub(output[key])
            cell.outputs = collapse_repeated_warnings(cell.outputs)
    nbformat.write(nb, path)
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('outdir', type=Path, help='directory to copy the sources into')
    parser.add_argument('notebooks', nargs='*',
                        help='prefixes of notebooks to execute, e.g. 00 05 (default: all)')
    args = parser.parse_args()
    outdir = args.outdir.resolve()
    directory = prepare(outdir)

    # progress bars are widgets as well, so switch them off
    config_dir = outdir / 'pyemma_cfg'
    config_dir.mkdir(exist_ok=True)
    os.environ['PYEMMA_CFG_DIR'] = str(config_dir)
    import pyemma
    pyemma.config.show_progress_bars = False
    pyemma.config.save(str(config_dir / 'pyemma.cfg'))

    scrub = scrubber(outdir)
    failed = False
    for path in sorted(directory.glob('*.ipynb')):
        if args.notebooks and not path.name.startswith(tuple(args.notebooks)):
            continue
        print(f'executing {path.name}', flush=True)
        for index, error in execute(path, scrub):
            failed = True
            message = scrub(error).split('\n')[0][:300]
            print(f'  cell {index}: {message}', flush=True)
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
