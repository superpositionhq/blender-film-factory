"""Runs inside Blender, started by tools/task_check: run a solver's script in the scene that is open, then save.

  blender -b <copy of start.blend> --python run_answer.py -- <script.py> <out.blend>

The script runs as __main__ with its own folder as the working directory. Prints RUN_ANSWER_OK after the save.
"""
import os
import sys

import bpy

script, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.chdir(os.path.dirname(os.path.abspath(script)))
exec(compile(open(script, encoding='utf-8').read(), script, 'exec'), {'__name__': '__main__', '__file__': script})
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True)
print('RUN_ANSWER_OK')
