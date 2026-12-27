import subprocess
import sys

import pytest
from conftest import ROOT

from brick.__main__ import main


def test_writes_both_halves(tmp_path):
    # For real, in its own process: the workers have to find their way back in.
    done = subprocess.run([sys.executable, "-m", "brick", "--out", str(tmp_path)], cwd=ROOT, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    names = {f"brick-{side}-fdm.{kind}" for side in ("left", "right") for kind in ("step", "stl")}
    assert {f.name for f in tmp_path.iterdir()} == names
    assert all(f.stat().st_size > 10_000 for f in tmp_path.iterdir())


def test_says_what_is_wrong(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["brick", "--tent", "60"])
    with pytest.raises(SystemExit):
        main()
    assert "tent must be" in capsys.readouterr().err
