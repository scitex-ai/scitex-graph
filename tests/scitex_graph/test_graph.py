import csv
import json
import xml.etree.ElementTree as ET
from io import StringIO

import pytest

from scitex_graph import aggregate, find_paths, paths_from_json, prune


def test_directed_counts_and_duplicate_observations():
    paths = [("a", "b", "a", "b"), ("b", "a"), ("isolated",)]
    graph = aggregate(paths)
    assert graph.path_count == 3
    assert dict(graph.nodes) == {"a": 2, "b": 2, "isolated": 1}
    assert graph.edges == (("a", "b", 1), ("b", "a", 2))


def test_prune_and_find_paths_keep_original_order():
    paths = [("a", "b"), ("b", "a"), ("a", "c"), ("a", "b")]
    assert prune(paths, edges=[("a", "b")]) == (("b", "a"), ("a", "c"))
    assert prune(paths, nodes=["b"]) == (("a", "c"),)
    assert find_paths(paths, "b") == (("a", "b"), ("b", "a"), ("a", "b"))
    assert find_paths(paths, "unknown") == ()


def test_json_csv_and_svg_escape_labels():
    paths = paths_from_json('[["A<&", "B,2"], ["B,2", "B,2"]]')
    graph = aggregate(paths)
    assert json.loads(graph.to_json())["path_count"] == 2
    assert list(csv.reader(StringIO(graph.to_csv())))[1] == ["A<&", "B,2", "1"]
    svg = ET.fromstring(graph.to_svg())
    assert "A<&" in "".join(svg.itertext())
    assert len(svg.findall("{*}path")) == 2
    assert svg.find("{*}defs/{*}marker/{*}path") is not None


@pytest.mark.parametrize("text", ['{}', '["A"]', '[[]]', '[[""]]', '[[1]]'])
def test_rejects_invalid_path_json(text):
    with pytest.raises(ValueError):
        paths_from_json(text)


def test_empty_input_and_pruning_all_paths():
    graph = aggregate(prune([("x",)], nodes=["x"]))
    assert graph.path_count == 0
    assert not graph.edges
    assert "No paths" in graph.to_svg()
