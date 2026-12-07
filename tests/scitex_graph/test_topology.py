import pytest

from scitex_graph import Topology


def test_declared_isolated_node_is_visited():
    graph = Topology([12, 17, 99], [(12, 17)])

    assert graph.bfs(99) == (99,)


def test_directed_neighbors_follow_edge_order_and_coalesce_repeats():
    graph = Topology([0, 1, 2], [(0, 2), (0, 1), (0, 2), (1, 2)])

    assert graph.neighbors(0) == (2, 1)


def test_bfs_visits_layers_in_neighbor_order():
    graph = Topology(
        ["root", "left", "right", "leaf"],
        [("root", "right"), ("root", "left"), ("left", "leaf"), ("right", "leaf")],
    )

    assert graph.bfs("root") == ("root", "right", "left", "leaf")


def test_undirected_shortest_path_uses_reverse_edges():
    graph = Topology([0, (1, 2), None], [(0, (1, 2)), ((1, 2), None)], directed=False)

    assert graph.shortest_path(None, 0) == (None, (1, 2), 0)


def test_shortest_path_breaks_ties_by_neighbor_order():
    graph = Topology(
        ["root", "left", "right", "leaf"],
        [("root", "right"), ("root", "left"), ("left", "leaf"), ("right", "leaf")],
    )

    assert graph.shortest_path("root", "leaf") == ("root", "right", "leaf")


def test_directed_shortest_path_returns_none_when_unreachable():
    graph = Topology([0, 1], [(0, 1)])

    assert graph.shortest_path(1, 0) is None


def test_same_node_is_a_zero_edge_path():
    graph = Topology([0], [])

    assert graph.shortest_path(0, 0) == (0,)


def test_shortest_path_handles_an_id_that_is_only_equal_by_identity():
    start = float("nan")
    graph = Topology([start, "end"], [(start, "end")])

    assert graph.shortest_path(start, "end") == (start, "end")


def test_topological_order_handles_branch_join_and_isolated_node():
    graph = Topology(
        ["leaf", "root", "right", "left", "isolated"],
        [("root", "left"), ("root", "right"), ("right", "leaf"), ("left", "leaf")],
    )

    assert graph.topological_order() == ("root", "isolated", "left", "right", "leaf")


@pytest.mark.parametrize("edges", [[(0, 0)], [(0, 1), (1, 0)]])
def test_topological_order_rejects_a_directed_cycle(edges):
    graph = Topology([0, 1, 2], edges)

    with pytest.raises(ValueError, match="Cycle"):
        graph.topological_order()


def test_bfs_terminates_on_cycle():
    graph = Topology([0, 1, 2], [(0, 1), (1, 2), (2, 0)])

    assert graph.bfs(0) == (0, 1, 2)


def test_topological_order_rejects_undirected_graph():
    graph = Topology([0, 1], [(0, 1)], directed=False)

    with pytest.raises(ValueError, match="directed"):
        graph.topological_order()


def test_new_edge_requires_declared_endpoints():
    with pytest.raises(ValueError, match="undeclared node"):
        Topology(["declared"], [("declared", "unknown")])


def test_bfs_rejects_undeclared_start():
    graph = Topology([0], [])

    with pytest.raises(KeyError):
        graph.bfs(1)


def test_shortest_path_rejects_undeclared_target():
    graph = Topology([0], [])

    with pytest.raises(KeyError):
        graph.shortest_path(0, 1)
