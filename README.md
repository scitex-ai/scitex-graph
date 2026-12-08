# SciTeX Graph

<p align="center">
  <a href="https://scitex.ai"><img src="https://raw.githubusercontent.com/scitex-ai/.github/7dcc33cc93d44983710e5e3b19a73853766c2483/profile/assets/scitex-icon.png" alt="SciTeX" width="80"></a>
</p>

SciTeX Graph is a standard-library toolkit for directed and undirected graphs. It supports topology traversal and ordering, plus aggregation and export of observed paths.

```bash
python -m pip install scitex-graph
```

## Traverse a graph

```python
from scitex_graph import Topology

graph = Topology(["A", "B", "C", "isolated"], [("A", "B"), ("B", "C")])
assert graph.bfs("A") == ("A", "B", "C")
assert graph.shortest_path("A", "C") == ("A", "B", "C")
assert graph.shortest_path("A", "isolated") is None
assert graph.topological_order().index("A") < graph.topological_order().index("C")
```

Use `directed=False` to traverse undirected edges. For directed graphs, topological ordering raises `ValueError` when a cycle prevents ordering.

## Aggregate observed paths

A node or directed edge contributes once per input path. Repeated input paths count as separate observations.

```python
from scitex_graph import aggregate, find_paths, paths_from_json, prune

paths = paths_from_json('[["A", "B", "D"], ["A", "C", "D"], ["A", "B", "D"]]')
full = aggregate(paths)
remaining = aggregate(prune(paths, edges=[("A", "B")]))
assert (full.path_count, remaining.path_count) == (3, 1)
assert len(find_paths(paths, "B")) == 2

print(full.to_csv())
```

Use `to_json()` for structured output, `to_csv()` for an edge table, and `to_svg()` for a standalone graph. The package uses the Python standard library.

Copyright 2026 SciTeX Inc. [AGPL-3.0-only](LICENSE).
