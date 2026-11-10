"""Export figures at their placement size."""

import xml.etree.ElementTree as ET


def placement(path, width_mm):
    """Record actual aspect ratio and effective DPI, including Graphviz/PyVista."""
    if path.suffix == ".svg":
        box = ET.parse(path).getroot().attrib["viewBox"].split()
        width, height = float(box[2]), float(box[3])
        return {"height_mm": width_mm * height / width, "dpi_effective": None}
    from PIL import Image

    with Image.open(path) as image:
        dpi = image.width / (width_mm / 25.4)
        if dpi < 300:
            raise ValueError("Raster figure below 300 effective dpi")
        return {"height_mm": width_mm * image.height / image.width, "dpi_effective": dpi}


def save(fig, output, spec):
    import matplotlib.pyplot as plt

    stem = spec.id.replace("-", "_") + "_v01"
    paths = []
    try:
        fig.set_size_inches(spec.width_mm / 25.4, spec.height_mm / 25.4)
        for ext in ("svg", "png"):
            path = output / f"{stem}.{ext}"
            fig.savefig(
                path, dpi=320, bbox_inches=None, metadata={"Date": None} if ext == "svg" else None
            )
            paths.append(path)
    finally:
        plt.close(fig)
    return paths
