"""Nonnegative weighted routes and independently evaluated shortest distances."""

import heapq
import math


def shortest_path(graph, source, destination, *, hierarchical=False):
    if hierarchical:
        return HierarchicalRouter(graph).query(source, destination)
    edges = {}
    for a, b, w in graph:
        if not math.isfinite(w) or w < 0:
            raise ValueError("finite nonnegative edges required")
        edges.setdefault(a, []).append((b, w))
    heap = [(0.0, 0, (source,))]
    best = {source: 0.0}
    expanded = 0
    while heap:
        cost, _, path = heapq.heappop(heap)
        node = path[-1]
        if cost != best[node]:
            continue
        expanded += 1
        if node == destination:
            return path, cost, expanded
        for child, w in sorted(edges.get(node, ())):
            following = cost + w
            if following < best.get(child, float("inf")):
                best[child] = following
                # Hierarchy is an explicit tie-break over clusters, not an inadmissible heuristic.
                group = abs(child // 4 - destination // 4) if hierarchical else 0
                heapq.heappush(heap, (following, group, path + (child,)))
    return (), None, expanded


class HierarchicalRouter:
    """Exact two-level boundary overlay; local shortest paths retain witnesses."""

    def __init__(self, graph):
        self.graph = tuple(graph)
        self.local = {}
        self.ports = {}
        self.paths = {}
        self.overlay = []
        self.preparation_expansions = 0
        for a, b, w in graph:
            if not math.isfinite(w) or w < 0:
                raise ValueError("finite nonnegative edges required")
            if a // 4 == b // 4:
                self.local.setdefault(a // 4, []).append((a, b, w))
            else:
                self.ports.setdefault(a // 4, set()).add(a)
                self.ports.setdefault(b // 4, set()).add(b)
                self.overlay.append((a, b, w))
                self.paths[a, b] = (a, b)
        for cluster, ports in sorted(self.ports.items()):
            for a in sorted(ports):
                for b in sorted(ports):
                    if a == b:
                        continue
                    path, cost, expanded = shortest_path(self.local.get(cluster, ()), a, b)
                    self.preparation_expansions += expanded
                    if cost is not None:
                        self.overlay.append((a, b, cost))
                        self.paths[a, b] = path

    def query(self, source, destination):
        edges = list(self.overlay)
        paths = dict(self.paths)
        expanded = 0
        for a, b in (
            [(source, p) for p in sorted(self.ports.get(source // 4, ())) if p != source]
            + [
                (p, destination)
                for p in sorted(self.ports.get(destination // 4, ()))
                if p != destination
            ]
            + (
                [(source, destination)]
                if source // 4 == destination // 4 and source != destination
                else []
            )
        ):
            path, cost, visits = shortest_path(self.local.get(a // 4, ()), a, b)
            expanded += visits
            if cost is not None:
                edges.append((a, b, cost))
                paths[a, b] = path
        overlay, cost, visits = shortest_path(edges, source, destination)
        expanded += visits
        if cost is None:
            return (), None, expanded
        full = [source]
        for a, b in zip(overlay, overlay[1:], strict=False):
            full.extend(paths[a, b][1:])
        # Zero-cost ties can revisit an original boundary inside a local witness.
        simple = []
        for node in full:
            if node in simple:
                simple = simple[: simple.index(node) + 1]
            else:
                simple.append(node)
        return tuple(simple), cost, expanded


def reference_distance(graph, source, destination):
    nodes = {i for a, b, _ in graph for i in (a, b)} | {source, destination}
    distances = {n: float("inf") for n in nodes}
    distances[source] = 0.0
    # Bellman-Ford uses no routing implementation or returned path.
    for _ in range(len(nodes) - 1):
        changed = False
        for a, b, w in graph:
            if distances[a] + w < distances[b]:
                distances[b] = distances[a] + w
                changed = True
        if not changed:
            break
    return distances[destination] if math.isfinite(distances[destination]) else None


def enumerate_paths(graph, source, destination):
    edges = {}
    for a, b, w in graph:
        edges.setdefault(a, []).append((b, w))
    best = None
    stack = [(source, 0.0, (source,))]
    while stack:
        node, cost, path = stack.pop()
        if node == destination:
            best = cost if best is None else min(best, cost)
            continue
        stack.extend(
            (child, cost + w, path + (child,))
            for child, w in edges.get(node, ())
            if child not in path
        )
    return best
