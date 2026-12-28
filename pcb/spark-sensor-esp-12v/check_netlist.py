#!/usr/bin/env python3
"""Assert spark-sensor-esp-12v.net equals netlist_expected.py, with the check of ../spark-sensor-esp."""
import os
import sys

from v1 import HERE, load

_old = load("check_netlist")
_old.read.__defaults__ = (os.path.join(HERE, "spark-sensor-esp-12v.net"),)
read = _old.read

if __name__ == "__main__":
    sys.exit(bool(_old.main()))
