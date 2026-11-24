"""Finite nested spherical responsibility templates, without adding processors."""

import numpy as np

from trinity.qcd.audit import digest
from trinity.qcd.geometry import Sphere


class SphericalResponsibilities:
    def __init__(self, regions, levels):
        if not 2 <= levels <= 5:
            raise ValueError("uncertified template depth")
        self.levels = levels
        self.regions = {}
        self.checks = 0
        self.children = {}
        self.roots = {}
        self.max_depth = 0
        for region in regions:
            root = Sphere(str(region), np.array([region * 10.0, 0.0, 0.0]), 4.0)
            self.roots[region] = root
            leaves = {str(region): root}
            for _ in range(2, levels):
                following = {}
                for name, parent in leaves.items():
                    for bit in range(2):
                        center = parent.center + np.array(
                            [(-1 if bit == 0 else 1) * parent.radius * 0.4, 0.0, 0.0]
                        )
                        child = Sphere(f"{name}/{bit}", center, parent.radius * 0.4)
                        if not parent.contains(child):
                            raise ValueError("uncertified containment")
                        following[child.id] = child
                        self.children.setdefault(parent.id, []).append(child)
                leaves = following
            self.regions[region] = leaves

    def mapping(self, catalog):
        result = {}
        for task in catalog:
            region = task["region"]
            path = str(region)
            # Deterministic identity supplies a semantic anchor; it is not authorization.
            for level in range(3, self.levels + 1):
                path += f"/{int(digest(task['id'] + str(level))[:8], 16) % 2}"
            point = self.regions[region][path].center
            covering = []
            pending = [(self.roots[region], 1)]
            while pending:
                sphere, depth = pending.pop()
                self.checks += 1
                self.max_depth = max(self.max_depth, depth)
                if np.linalg.norm(point - sphere.center) <= sphere.radius * (1 + 1e-12):
                    if sphere.id in self.children:
                        pending.extend((child, depth + 1) for child in self.children[sphere.id])
                    else:
                        covering.append(sphere.id)
            if not covering:
                raise ValueError("uncovered responsibility anchor")
            result[task["id"]] = tuple((name, 1 / len(covering)) for name in sorted(covering))
        return result
