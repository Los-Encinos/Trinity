"""Versioned experimental composition; historical protocols retain their identity."""

from .config import describe, resolve

PROTOCOL_VERSION = "trinity-unification-exploratory-v0.1"

__all__ = ["PROTOCOL_VERSION", "describe", "resolve"]
