"""
tests/conftest.py

Ensures the project root (the directory that contains main.py) is importable
when running the test-suite, so `import main` works regardless of the directory
pytest is launched from.
"""
import os
import sys

# Project root = parent of this tests/ directory.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
