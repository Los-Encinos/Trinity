"""Physical bounds and narrative checks, not snapshots of implementation."""

import pytest

from trinity.viz.editorial import diagram_placement, narrative_arrows, write_css
from trinity.viz.models import FigureSpec


def test_tall_diagram_fits_both_axes(tmp_path):
    svg = tmp_path / "tall.svg"
    svg.write_text('<svg viewBox="0 0 100 400"><text font-size="12">A</text></svg>')
    fitted = diagram_placement(svg, 140, 55, "simple")
    assert fitted["height_mm"] == pytest.approx(55)
    assert fitted["width_mm"] == pytest.approx(13.75)
    assert fitted["editorial_warnings"]  # Shrinking alone is not adequate.


def test_complex_exception_requires_explanation():
    with pytest.raises(ValueError, match="justification"):
        FigureSpec("fig-tri-large", "diagram", None, "Architecture", "Nodes", layout="complex")


def test_arrows_only_in_narrative():
    text = "A -> B\n$ f:A\\to B $\n" + chr(96) * 3 + "dot\nA -> B\n" + chr(96) * 3 + "\nA ↔ B"
    assert [f["line"] for f in narrative_arrows(text)] == [1, 6]
    assert [f["line"] for f in narrative_arrows("$$ A -> B $$\nA -> B")] == [2]
    assert [f["line"] for f in narrative_arrows("$$\nA -> B\n$$\nA -> B")] == [4]


def test_shared_body_css(tmp_path):
    from pathlib import Path

    write_css(Path("publication/tvs"), tmp_path / "composition.css")
    css = (tmp_path / "composition.css").read_text()
    assert "1.36363636" in css  # 15pt baseline with an 11pt body.


def test_rendered_baseline_after_renderer_defaults(tmp_path):
    import shutil
    import subprocess
    import xml.etree.ElementTree as ET

    quarto, extract = shutil.which("quarto"), shutil.which("pdftotext")
    if not quarto or not extract:
        pytest.skip("Quarto/Typst and Poppler required for physical typography check")
    (tmp_path / "templates").mkdir()
    shutil.copy2("publication/tvs/templates/composition.typ", tmp_path / "templates")
    shutil.copy2("publication/tvs/editorial.json", tmp_path / "editorial.json")
    source = tmp_path / "sample.typ"
    source.write_text(
        '#import "templates/composition.typ": tvs-compose\n'
        "#set par(leading: 0pt)\n#show: tvs-compose\n"
        "Prueba texto.#linebreak()Prueba texto.#linebreak()Prueba texto.",
        encoding="utf-8",
    )
    subprocess.run(
        [quarto, "typst", "compile", str(source), str(tmp_path / "sample.pdf")],
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [extract, "-bbox", str(tmp_path / "sample.pdf"), str(tmp_path / "sample.html")],
        check=True,
        capture_output=True,
    )
    y = [
        float(word.attrib["yMin"])
        for word in ET.parse(tmp_path / "sample.html").iter()
        if word.tag.endswith("word") and word.text == "Prueba"
    ]
    assert len(y) == 3
    assert [y[1] - y[0], y[2] - y[1]] == pytest.approx([15, 15], abs=0.01)


def test_reference_blocks_keep_baseline_and_entry_gap(tmp_path):
    import shutil
    import subprocess
    import xml.etree.ElementTree as ET

    quarto, extract = shutil.which("quarto"), shutil.which("pdftotext")
    if not quarto or not extract:
        pytest.skip("Quarto/Typst and Poppler required")
    (tmp_path / "templates").mkdir()
    shutil.copy2("publication/tvs/templates/composition.typ", tmp_path / "templates")
    shutil.copy2("publication/tvs/editorial.json", tmp_path / "editorial.json")
    (tmp_path / "refs.typ").write_text(
        '#import "templates/composition.typ": *\n#show: tvs-compose\n'
        "#tvs-bibliography[\n#block[[1]Primera entrada.] <ref-one>\n"
        "#block[[2]Segunda entrada.] <ref-two>\n]\n",
        encoding="utf-8",
    )
    subprocess.run(
        [quarto, "typst", "compile", str(tmp_path / "refs.typ"), str(tmp_path / "refs.pdf")],
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [extract, "-bbox", str(tmp_path / "refs.pdf"), str(tmp_path / "refs.xml")],
        check=True,
        capture_output=True,
    )
    words = [w for w in ET.parse(tmp_path / "refs.xml").iter() if w.tag.endswith("word")]
    first = next(w for w in words if w.text == "Primera")
    second = next(w for w in words if w.text == "Segunda")
    assert float(second.attrib["yMin"]) - float(first.attrib["yMin"]) == pytest.approx(
        16.5, abs=0.01
    )
    assert float(second.attrib["xMin"]) == pytest.approx(float(first.attrib["xMin"]), abs=0.01)


def test_qcd_policy_table_survives_markdown_conversion():
    import json
    import shutil
    import subprocess

    quarto = shutil.which("quarto")
    if not quarto:
        pytest.skip("Quarto/Pandoc required")
    result = subprocess.run(
        [quarto, "pandoc", "publication/qcd/v0.3.0/formalizacion.qmd", "--to=json"],
        check=True,
        capture_output=True,
        encoding="utf-8",
    )
    document = json.loads(result.stdout)
    tables = [b for b in document["blocks"] if b["t"] == "Table"]
    policy = next(t for t in tables if "C3" in json.dumps(t))
    row = next(row for body in policy["c"][4] for row in body[3] if "C3" in json.dumps(row))
    assert len(row[1]) == 3
    assert "Control de reponderación" in " ".join(
        s["c"] for s in row[1][-1][-1][0]["c"] if s["t"] == "Str"
    )
    assert r"\lvert E\rvert" in json.dumps(row, ensure_ascii=False).replace("\\\\", "\\")


def test_continuation_occupies_full_row(tmp_path):
    import shutil
    import subprocess
    import xml.etree.ElementTree as ET

    quarto, extract = shutil.which("quarto"), shutil.which("pdftotext")
    if not quarto or not extract:
        pytest.skip("Quarto/Typst and Poppler required")
    (tmp_path / "templates").mkdir()
    shutil.copy2("publication/tvs/templates/composition.typ", tmp_path / "templates")
    shutil.copy2("publication/tvs/editorial.json", tmp_path / "editorial.json")
    (tmp_path / "long.typ").write_text(
        '#import "templates/composition.typ": *\n#show: tvs-compose\n'
        "#set page(width: 400pt, height: 300pt, margin: 18pt)\n"
        "#tvs-continued(<tbl-check>)[\n#figure(table(columns: (40pt, 1fr),"
        "table.header([ND], [Descripción]),"
        "..range(30).map(i => ([#i], [Contenido repetido.])).flatten()),"
        'kind: "quarto-float-tbl", supplement: [Tabla], caption: [Prueba]) <tbl-check>\n]',
        encoding="utf-8",
    )
    subprocess.run(
        [quarto, "typst", "compile", str(tmp_path / "long.typ"), str(tmp_path / "long.pdf")],
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [extract, "-bbox", str(tmp_path / "long.pdf"), str(tmp_path / "long.xml")],
        check=True,
        capture_output=True,
    )
    pages = [p for p in ET.parse(tmp_path / "long.xml").iter() if p.tag.endswith("page")]
    assert len(pages) > 1
    for page in pages[1:]:
        words = [w for w in page.iter() if w.tag.endswith("word")]
        continuation = next(w for w in words if "continuación" in (w.text or ""))
        label = next(w for w in words if w.text == "Tabla")
        header = next(w for w in words if w.text == "ND")
        assert float(label.attrib["yMin"]) == pytest.approx(
            float(continuation.attrib["yMin"]), abs=0.01
        )
        assert float(header.attrib["yMin"]) > float(continuation.attrib["yMax"])
