"""Load the two student agents for a match."""

import importlib.util
from pathlib import Path

from base_ai import BaseAI

STUDENTS = Path(__file__).parent / "students"


def _load_file(path: Path) -> type:
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    if hasattr(mod, "StudentAI") and issubclass(mod.StudentAI, BaseAI):
        return mod.StudentAI
    for obj in vars(mod).values():
        if isinstance(obj, type) and issubclass(obj, BaseAI) and obj is not BaseAI:
            return obj
    raise AttributeError(f"{path.name} must define class StudentAI(BaseAI)")


def load_players():
    """Return (player1_ai, player2_ai). player_id is 1 (black) or 2 (white)."""
    p1 = _load_file(STUDENTS / "player1.py")(1)
    p2 = _load_file(STUDENTS / "player2.py")(2)
    return p1, p2
