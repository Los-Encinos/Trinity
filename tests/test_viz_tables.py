"""Native table escaping and missing-value handling."""

import pandas as pd
import pytest

from trinity.viz.tables import markdown_table


def test_table_handles_header_cells_null_and_precision():
    frame = pd.DataFrame({"A|B": [1.234567, None], "Name": ["x|y\nz", "*text*"]})
    text = markdown_table(frame)
    assert "A\\|B" in text and "x\\|y z" in text
    assert "1.2346" in text and "—" in text and "\\*text\\*" in text
    with pytest.raises(ValueError):
        markdown_table(frame.iloc[:0])
