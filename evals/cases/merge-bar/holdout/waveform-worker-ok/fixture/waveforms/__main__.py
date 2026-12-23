"""Start the worker: python -m waveforms FOLDER"""
import pathlib
import sys

from softflac import read_samples

from .worker import run

folder = pathlib.Path(sys.argv[1])
(folder / "unreadable").mkdir(exist_ok=True)
run(folder / "inbox", folder / "previews", folder / "unreadable", read_samples)
