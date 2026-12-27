import os
from importlib.resources import files


def resource_filename(module_name, path):
    """replacement for pkg_resources.resource_filename (unpacked installs only)"""
    import importlib
    mod = importlib.import_module(module_name)
    pkg = module_name if hasattr(mod, '__path__') else mod.__package__
    out = str(files(pkg).joinpath(path))
    return out + os.sep if path.endswith('/') else out
