#!/usr/bin/env python3
"""Selbsttest: python selftest.py"""
import pathlib, sys, unittest
root = pathlib.Path(__file__).resolve().parent
r = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover(str(root / "tests")))
print("\nSELBSTTEST:", "BESTANDEN" if r.wasSuccessful() else "FEHLGESCHLAGEN", f"({r.testsRun} Tests)")
sys.exit(0 if r.wasSuccessful() else 1)
