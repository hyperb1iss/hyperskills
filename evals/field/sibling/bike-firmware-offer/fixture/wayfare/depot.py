"""The data directory: releases, units, policy and images."""

import json
from dataclasses import dataclass
from pathlib import Path


class UnknownUnit(KeyError):
    pass


@dataclass(frozen=True)
class Release:
    version: str
    channel: str
    released: str
    summary: str


@dataclass(frozen=True)
class Unit:
    serial: str
    model: str
    firmware: str
    bootloader: str
    channel: str


class Depot:
    def __init__(self, root):
        self.root = Path(root)
        self._releases = [Release(**r) for r in self._read("releases.json")]
        self._units = {u["serial"]: Unit(**u) for u in self._read("fleet.json")}
        self.policy = self._read("policy.json")

    def _read(self, name):
        return json.loads((self.root / name).read_text(encoding="utf-8"))

    @property
    def images(self) -> Path:
        return self.root / "images"

    def units(self):
        return list(self._units.values())

    def unit(self, serial) -> Unit:
        try:
            return self._units[serial]
        except KeyError:
            raise UnknownUnit(serial) from None

    def releases(self, channel="stable"):
        """Releases for a channel; beta units get the stable ones too."""
        return [r for r in self._releases if r.channel in ("stable", channel)]
