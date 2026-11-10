"""Read actual R1 spheres and keep the exact planar section."""


def spheres(report):
    result = report["runs"][report["baseline"]]["result"]
    return result["initial_generation"]["spheres"], result["first_generation"]["spheres"]


def section(report):
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle

    fig, ax = plt.subplots(layout="constrained")
    for generation, group in enumerate(spheres(report)):
        for index, sphere in enumerate(group, 1):
            x, y, z = sphere["center"]
            r = sphere["radius"]
            if abs(z) > r:
                continue
            radius = (r * r - z * z) ** 0.5
            ax.add_patch(
                Circle(
                    (x, y),
                    radius,
                    fill=False,
                    edgecolor="#111111",
                    linestyle="--" if generation == 0 else "-",
                )
            )
            label = f"P{index}" if generation == 0 else f"H{index}"
            ax.annotate(
                label,
                (x, y),
                xytext=(0, 12 if generation == 0 else -18),
                textcoords="offset points",
                ha="center",
                fontsize=9,
            )
    ax.autoscale_view()
    ax.set(xlabel="x (L)", ylabel="y (L)", aspect="equal")
    return fig
