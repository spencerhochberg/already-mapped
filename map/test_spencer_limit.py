"""Run: python3 map/test_spencer_limit.py   (or pytest map/)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spencer_limit import limit  # noqa: E402


def test_spencer_limit():
    r = limit()
    assert r["ideas"] == 38
    assert round(r["H"], 3) == 5.168
    assert round(r["L"], 3) == 5.222
    assert round(r["log2N"], 3) == 5.248
    assert round(r["ratio"], 2) == 1.01


if __name__ == "__main__":
    test_spencer_limit()
    print("ok: H 5.168, L 5.222, log2 38 5.248, L/H 1.01")
