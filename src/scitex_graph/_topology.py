# Copyright 2026 SciTeX Inc.
# SPDX-License-Identifier: AGPL-3.0-only
"""Traverse explicitly declared nodes and edges."""

from __future__ import annotations

from collections import deque
from collections.abc import Hashable, Iterable, Iterator
from typing import Generic, TypeVar

_Node = TypeVar("_Node", bound=Hashable)


class Topology(Generic[_Node]):
    """An unweighted graph whose traversal order follows input order.

    Every edge endpoint must appear in `nodes`. Repeated nodes and edges
    are coalesced. Directed neighbors follow outgoing edges. Undirected
    edges contribute both directions.
    """

    def __init__(
        self,
        nodes: Iterable[_Node],
        edges: Iterable[tuple[_Node, _Node]],
        *,
        directed: bool = True,
    ) -> None:
        outgoing: dict[_Node, dict[_Node, None]] = {node: {} for node in nodes}
        for source, target in edges:
            if source not in outgoing or target not in outgoing:
                raise ValueError(f"Edge {(source, target)!r} references an undeclared node.")
            outgoing[source][target] = None
            if not directed:
                outgoing[target][source] = None
        self._outgoing = {node: tuple(neighbors) for node, neighbors in outgoing.items()}
        self._directed = directed

    @property
    def nodes(self) -> tuple[_Node, ...]:
        """Return distinct nodes in their declaration order."""
        return tuple(self._outgoing)

    @property
    def directed(self) -> bool:
        """Whether edges have a single direction."""
        return self._directed

    def neighbors(self, node: _Node) -> tuple[_Node, ...]:
        """Return neighbors in the order their edges were first declared."""
        return self._outgoing[node]

    def bfs(self, start: _Node) -> tuple[_Node, ...]:
        """Return the reachable nodes in breadth-first discovery order."""
        return (start, *(node for node, _ in self._walk(start)))

    def shortest_path(self, start: _Node, target: _Node) -> tuple[_Node, ...] | None:
        """Return a shortest unweighted path, or None if the target is unreachable."""
        self.neighbors(target)
        if target in {start}:
            return (start,)

        predecessors: dict[_Node, _Node] = {}
        for node, parent in self._walk(start):
            predecessors[node] = parent
            if target in predecessors:
                path = [node]
                while path[-1] in predecessors:
                    path.append(predecessors[path[-1]])
                return tuple(reversed(path))
        return None

    def topological_order(self) -> tuple[_Node, ...]:
        """Order a directed acyclic graph, raising ValueError on a cycle."""
        if not self._directed:
            raise ValueError("Topological ordering requires a directed graph.")

        indegree = dict.fromkeys(self._outgoing, 0)
        for neighbors in self._outgoing.values():
            for target in neighbors:
                indegree[target] += 1

        ready = deque(node for node in self._outgoing if indegree[node] == 0)
        order: list[_Node] = []
        while ready:
            node = ready.popleft()
            order.append(node)
            for target in self._outgoing[node]:
                indegree[target] -= 1
                if indegree[target] == 0:
                    ready.append(target)

        if len(order) != len(self._outgoing):
            raise ValueError("Cycle detected in directed graph.")
        return tuple(order)

    def _walk(self, start: _Node) -> Iterator[tuple[_Node, _Node]]:
        """Yield each newly discovered node alongside its predecessor."""
        self.neighbors(start)
        visited = {start}
        queue = deque([start])
        while queue:
            parent = queue.popleft()
            for node in self._outgoing[parent]:
                if node in visited:
                    continue
                visited.add(node)
                queue.append(node)
                yield node, parent
