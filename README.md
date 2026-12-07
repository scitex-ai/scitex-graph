# SciTeX Graph

SciTeX Graph aggregates directed paths, compares them after excluding a node or edge, and finds the original paths through a node. Each node and directed edge contributes once per input path. Identical input paths count as distinct observations.

```bash
python -m pip install .
```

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
