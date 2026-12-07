# Copyright 2026 SciTeX Inc.
# SPDX-License-Identifier: AGPL-3.0-only
"""Count graph elements by the number of paths that contain them."""

from __future__ import annotations

import csv
import json
from collections import Counter
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass
from io import StringIO
from xml.etree.ElementTree import Element, SubElement, tostring

_Path = tuple[str, ...]
_Edge = tuple[str, str]


def _validated_paths(paths: Iterable[Sequence[str]]) -> Iterator[_Path]:
    for path in paths:
        if isinstance(path, (str, bytes)):
            raise TypeError("Each path must be a sequence of node IDs.")
        nodes = tuple(path)
        if not nodes or any(not isinstance(node, str) or not node.strip() for node in nodes):
            raise ValueError("Each path must contain at least one non-empty string node ID.")
        yield nodes


def _edges(path: _Path) -> Iterator[_Edge]:
    return zip(path, path[1:])


@dataclass(frozen=True)
class Graph:
    """A directed graph with path counts for each node and edge."""

    path_count: int
    nodes: tuple[tuple[str, int], ...]
    edges: tuple[tuple[str, str, int], ...]

    def to_json(self) -> str:
        """Export path count and node and edge weights as JSON."""
        return json.dumps(
            {
                "path_count": self.path_count,
                "nodes": [{"id": node, "count": count} for node, count in self.nodes],
                "edges": [
                    {"source": source, "target": target, "count": count}
                    for source, target, count in self.edges
                ],
            },
            ensure_ascii=False,
        )

    def to_csv(self) -> str:
        """Export weighted edges as a CSV table."""
        buffer = StringIO(newline="")
        writer = csv.writer(buffer, lineterminator="\n")
        writer.writerow(("source", "target", "count"))
        writer.writerows(self.edges)
        return buffer.getvalue()

    def to_svg(self) -> str:
        """Render a static graph with direction arrows and weighted edges."""
        spacing, height = 142, 210
        width = max(spacing, spacing * len(self.nodes))
        middle = height // 2
        positions = {node: spacing * i + spacing // 2 for i, (node, _) in enumerate(self.nodes)}
        svg = Element(
            "svg",
            xmlns="http://www.w3.org/2000/svg",
            viewBox=f"0 0 {width} {height}",
            width=str(width),
            height=str(height),
            role="img",
        )
        SubElement(svg, "title").text = f"Directed graph from {self.path_count} paths"
        if not self.nodes:
            SubElement(svg, "text", x="12", y=str(middle), fill="#243853").text = "No paths"
            return tostring(svg, encoding="unicode")

        marker = SubElement(
            SubElement(svg, "defs"), "marker", id="arrow", markerWidth="6", markerHeight="6",
            refX="5", refY="3", orient="auto",
        )
        SubElement(marker, "path", d="M 0 0 L 6 3 L 0 6 Z", fill="#55728f")
        for source, target, count in self.edges:
            start, end = positions[source], positions[target]
            if start == end:
                path = f"M {start-14} {middle-10} C {start-54} 25 {start+54} 25 {start+14} {middle-10}"
                label_x, label_y = start, 46
            else:
                direction = 1 if end > start else -1
                control_y = 12 if direction == 1 else height - 12
                label_x, label_y = (start + end) / 2, (middle + control_y) / 2
                path = (
                    f"M {start+direction*17} {middle} "
                    f"Q {label_x} {control_y} {end-direction*21} {middle}"
                )
            SubElement(svg, "path", {
                "d": path, "fill": "none", "stroke": "#55728f",
                "stroke-width": str(min(4.5, 1 + 0.35*count)),
                "marker-end": "url(#arrow)",
            })
            SubElement(svg, "text", {
                "x": str(label_x), "y": str(label_y - 5), "text-anchor": "middle",
                "font-family": "sans-serif", "font-size": "11", "fill": "#243853",
            }).text = str(count)
        for node, count in self.nodes:
            x = positions[node]
            circle = SubElement(svg, "circle", cx=str(x), cy=str(middle), r="16", fill="#1f527a")
            SubElement(circle, "title").text = f"{node} ({count} paths)"
            SubElement(svg, "text", {
                "x": str(x), "y": str(middle+34), "text-anchor": "middle",
                "font-family": "sans-serif", "font-size": "12", "fill": "#243853",
            }).text = node
        return tostring(svg, encoding="unicode")


def paths_from_json(text: str) -> tuple[_Path, ...]:
    """Read a JSON array of paths, each an array of non-empty string IDs."""
    raw = json.loads(text)
    if not isinstance(raw, list) or any(not isinstance(path, list) for path in raw):
        raise ValueError("Expected a JSON array of path arrays.")
    return tuple(_validated_paths(raw))


def aggregate(paths: Iterable[Sequence[str]]) -> Graph:
    """Count each node or directed edge at most once in each input path."""
    nodes: Counter[str] = Counter()
    edges: Counter[_Edge] = Counter()
    count = 0
    for path in _validated_paths(paths):
        nodes.update(set(path))
        edges.update(set(_edges(path)))
        count += 1
    return Graph(
        count,
        tuple(sorted(nodes.items())),
        tuple((source, target, n) for (source, target), n in sorted(edges.items())),
    )


def prune(
    paths: Iterable[Sequence[str]], *, nodes: Iterable[str] = (), edges: Iterable[_Edge] = (),
) -> tuple[_Path, ...]:
    """Keep only paths that contain none of the excluded nodes or directed edges."""
    blocked_nodes = set(nodes)
    blocked_edges = set(edges)
    return tuple(
        path for path in _validated_paths(paths)
        if blocked_nodes.isdisjoint(path) and blocked_edges.isdisjoint(_edges(path))
    )


def find_paths(paths: Iterable[Sequence[str]], node: str) -> tuple[_Path, ...]:
    """Retrieve paths that pass through a node, preserving the input order."""
    return tuple(path for path in _validated_paths(paths) if node in path)
