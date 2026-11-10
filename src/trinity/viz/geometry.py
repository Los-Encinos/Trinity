"""Optional PyVista rendering; no import of VTK in the scientific core."""

from .adapters.recursion import spheres

CAMERA = [(3.5, -4.2, 2.7), (0, 0, 0), (0, 0, 1)]


def render(report, output, spec):
    import pyvista as pv

    plotter = pv.Plotter(off_screen=True, window_size=(2400, 1500))
    try:
        plotter.set_background("white")
        for generation, group in enumerate(spheres(report)):
            for sphere in group:
                mesh = pv.Sphere(
                    radius=sphere["radius"],
                    center=sphere["center"],
                    theta_resolution=70,
                    phi_resolution=70,
                )
                plotter.add_mesh(
                    mesh,
                    color="#777777" if generation == 0 else "#111111",
                    opacity=0.15 if generation == 0 else 1,
                    smooth_shading=True,
                )
        plotter.camera_position = CAMERA
        plotter.camera.parallel_projection = True
        plotter.reset_camera()
        plotter.camera.zoom(1.3)
        plotter.reset_camera_clipping_range()
        plotter.add_text(
            "Vista ortografica; escala y unidades L en el corte complementario",
            position="lower_left",
            font_size=24,
            color="black",
        )
        path = output / (spec.id.replace("-", "_") + "_v01.png")
        plotter.screenshot(str(path))
        return [path], {
            "position": list(plotter.camera_position),
            "parallel_scale": plotter.camera.parallel_scale,
            "projection": "parallel",
            "clipping_range": list(plotter.camera.clipping_range),
            "resolution": [2400, 1500],
            "opacity": [0.15, 1],
            "spheres": spheres(report),
            "vtk": pv.vtk_version_info,
        }
    finally:
        plotter.close()
