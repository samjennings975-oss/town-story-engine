#!/usr/bin/env -S sh -c 'exec "$(dirname "$0")/../.venv-blender/bin/python" "$0" "$@"'
"""Stands in for the Blender program where it can't be installed: runs the same scripts with the bpy package from PyPI.

Takes Blender's own arguments: -b --python file.py -- args. Set up by shorts_setup.sh --3d.
"""
import runpy
import sys

import bpy  # noqa: F401  (has to load before the script does)

if "--version" in sys.argv:
    print("Blender", bpy.app.version_string)
    sys.exit()
script = sys.argv[sys.argv.index("--python") + 1]
bpy.ops.wm.read_factory_settings(use_empty=False)
runpy.run_path(script, run_name="__main__")
