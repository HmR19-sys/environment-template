"""All shots, ordered by start frame."""

import importlib

MODULES = ["act1", "act2", "act3", "act4", "act5", "act6", "act7", "act7b", "act8"]


def all_shots():
    from .base import REGISTRY
    for m in MODULES:
        try:
            importlib.import_module("." + m, __name__)
        except ModuleNotFoundError as e:
            if m not in str(e):
                raise
    return sorted(REGISTRY, key=lambda s: s.f0)
