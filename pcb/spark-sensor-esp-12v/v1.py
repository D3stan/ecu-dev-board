"""Load a script of ../spark-sensor-esp, so that what both boards share is written once.

This folder's netlist_expected.py wins over the one there, because the script's own folder comes first in sys.path.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, "..", "spark-sensor-esp")
if DIR not in sys.path:
    sys.path.append(DIR)


def load(name):
    spec = importlib.util.spec_from_file_location("v1_" + name, os.path.join(DIR, name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
