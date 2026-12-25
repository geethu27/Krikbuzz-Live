# api/index.py
import sys
from pathlib import Path

# Add the repo root to Python path so "backend.app.main" imports cleanly
root_dir = str(Path(__file__).resolve().parent.parent)
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from backend.app.main import app
