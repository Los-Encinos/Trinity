"""Strict, versioned publication inputs."""

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml


def contained(root, relative):
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError(f"Path escapes root: {relative}")
    return path


def strict(data, allowed):
    if not isinstance(data, dict) or set(data) - set(allowed):
        raise ValueError(f"Invalid fields; expected {allowed}")


@dataclass(frozen=True)
class SourceRef:
    manifest: str
    sha256: str
    protocol: str


@dataclass(frozen=True)
class FigureSpec:
    id: str
    family: str
    source: str | None
    caption: str
    alt: str
    width_mm: float = 160
    height_mm: float = 85
    parameters: dict = field(default_factory=dict)
    layout: str = "auto"
    justification: str = ""

    def __post_init__(self):
        if not re.fullmatch(r"fig-tri-[a-z0-9-]+", self.id):
            raise ValueError("Invalid figure ID")
        if self.family not in {"entanglement", "recursion", "diagram", "synthetic"}:
            raise ValueError("Unknown figure family")
        if not self.caption.strip() or not self.alt.strip():
            raise ValueError("Caption and alt are required")
        if not 20 <= self.width_mm <= 163.9 or not 20 <= self.height_mm <= 200:
            raise ValueError("Invalid final dimensions")
        if self.parameters:
            raise ValueError("This schema does not support parameter overrides")
        if self.layout not in {"auto", "simple", "complex"}:
            raise ValueError("Unknown editorial layout")
        if self.layout == "complex" and not self.justification.strip():
            raise ValueError("Complex diagram requires an editorial justification")


@dataclass(frozen=True)
class BuildConfig:
    root: Path
    path: Path
    profile: str
    sources: dict[str, SourceRef]
    figures: tuple[FigureSpec, ...]
    demo: bool = False

    @classmethod
    def load(cls, path):
        path = Path(path).resolve()
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        strict(data, {"schema_version", "root", "profile", "sources", "figures", "demo"})
        if data.get("schema_version") != 1:
            raise ValueError("Unsupported build schema")
        if data.get("profile") not in {"base", "autoral"}:
            raise ValueError("Unknown editorial profile")
        if not isinstance(data.get("demo", False), bool):
            raise ValueError("demo must be boolean")
        sources = {}
        for alias, value in data.get("sources", {}).items():
            strict(value, {"manifest", "sha256", "protocol"})
            sources[alias] = SourceRef(**value)
            if not re.fullmatch(r"[0-9a-f]{64}", sources[alias].sha256):
                raise ValueError("A pinned source manifest hash is required")
        figures = []
        for value in data["figures"]:
            strict(value, FigureSpec.__dataclass_fields__)
            figure = FigureSpec(**value)
            if figure.source is not None and figure.source not in sources:
                raise ValueError(f"Unknown source: {figure.source}")
            if figure.family in {"entanglement", "recursion"} and figure.source is None:
                raise ValueError("Real figures require a source")
            if figure.family == "synthetic" and not data.get("demo", False):
                raise ValueError("Synthetic figures require a demo build")
            figures.append(figure)
        if not figures or len({f.id for f in figures}) != len(figures):
            raise ValueError("Empty or duplicate figures")
        return cls(
            (path.parent / data["root"]).resolve(),
            path,
            data["profile"],
            sources,
            tuple(figures),
            data.get("demo", False),
        )
