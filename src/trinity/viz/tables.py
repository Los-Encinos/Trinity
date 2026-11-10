"""Plain, native Quarto tables, including safe headers and cells."""

import pandas as pd


def markdown_table(frame, precision=5):
    if frame.empty:
        raise ValueError("Empty table")

    def cell(value):
        if pd.isna(value):
            return "—"
        text = f"{value:.{precision}g}" if isinstance(value, float) else str(value)
        for char in ("\\", "|", "*", "_", "[", "]", "<", ">", "`", "$"):
            text = text.replace(char, "\\" + char)
        return " ".join(text.splitlines())

    lines = [
        "| " + " | ".join(cell(c) for c in frame.columns) + " |",
        "| "
        + " | ".join(
            "---:" if pd.api.types.is_numeric_dtype(frame[c]) else "---" for c in frame.columns
        )
        + " |",
    ]
    lines += [
        "| " + " | ".join(cell(v) for v in row) + " |"
        for row in frame.itertuples(index=False, name=None)
    ]
    return "\n".join(lines)
