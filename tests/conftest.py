"""Resolve the checkout modules when pytest is invoked as a console entrypoint."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
