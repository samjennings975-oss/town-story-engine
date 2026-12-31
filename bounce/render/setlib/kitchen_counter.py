"""kitchen_counter: the kitchen without its table, for scenes at the counter (nothing between them and the camera)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("setlib_kitchen", os.path.join(os.path.dirname(os.path.abspath(__file__)), "kitchen.py"))
_k = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_k)


def build(rng, lk):
    _k.build(rng, lk, table=False)
