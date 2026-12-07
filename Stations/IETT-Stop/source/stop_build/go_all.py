import bpy
SB = __import__("os").path.dirname(__import__("os").path.abspath(__file__))
for f in ('lib.py', 'mats.py', 'build_lod0.py', 'build_lod1.py', 'finish.py'):
    exec(open(SB + '/' + f, encoding='utf-8').read())
