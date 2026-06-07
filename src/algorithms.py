"""
Intelligent Route Planner - Routing Algorithms
This module implements BFS, DFS, and Dijkstra's algorithms.
"""

from collections import deque
import heapq
from typing import Dict, List, Set, Tuple, Optional
from .graph import Graph


def bfs(graph: Graph, start: str, end: str) -> Tuple[Optional[List[str]], int]:
    """
    Breadth-First Search (BFS) to find the shortest path in terms of number of edges.
    Returns:
        - List of node names representing the path, or None if no path exists.
        - Number of nodes visited during exploration.
    """
    if start not in graph.nodes or end not in graph.nodes:
        return None, 0

    if start == end:
        return [start], 1

    visited: Set[str] = set([start])
    # Queue stores tuples of: (current_node, path_to_current)
    queue = deque([(start, [start])])
    nodes_visited_count = 0

    while queue:
        current, path = queue.popleft()
        nodes_visited_count += 1

        if current == end:
            return path, nodes_visited_count

        for edge in graph.get_neighbors(current):
            neighbor = edge.target
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, path + [neighbor]))

    return None, nodes_visited_count


def dfs(graph: Graph, start: str, end: str) -> Tuple[Optional[List[str]], int]:
    """
    Depth-First Search (DFS) to explore paths (non-optimal for shortest path).
    Implemented iteratively using a stack to prevent recursion overflow and show stack logic.
    Returns:
        - List of node names representing the path, or None if no path exists.
        - Number of nodes visited during exploration.
    """
    if start not in graph.nodes or end not in graph.nodes:
        return None, 0

    if start == end:
        return [start], 1

    visited: Set[str] = set()
    # Stack stores tuples of: (current_node, path_to_current)
    stack = [(start, [start])]
    nodes_visited_count = 0

    while stack:
        current, path = stack.pop()
        nodes_visited_count += 1

        if current == end:
            return path, nodes_visited_count

        if current not in visited:
            visited.add(current)
            # Traverse neighbors. We reverse the list of neighbors to maintain 
            # consistent ordering with typical recursive implementations.
            for edge in reversed(graph.get_neighbors(current)):
                neighbor = edge.target
                if neighbor not in visited:
                    stack.append((neighbor, path + [neighbor]))

    return None, nodes_visited_count


def dijkstra(
    graph: Graph, start: str, end: str, optimize_by: str = "distance"
) -> Tuple[Optional[List[str]], float, int]:
    """
    Dijkstra's Algorithm using a Min-Heap (Priority Queue).
    Optimizes path based on edge weights: distance (km) or travel time (minutes).
    
    Args:
        graph: The city Graph object.
        start: Name of source landmark.
        end: Name of destination landmark.
        optimize_by: Metric to minimize ('distance' or 'time').
        
    Returns:
        - List of node names representing the optimal path, or None if no path.
        - Total path weight (distance in km or travel time in minutes).
        - Number of nodes popped from priority queue (exploration metric).
    """
    if start not in graph.nodes or end not in graph.nodes:
        return None, float("inf"), 0

    # Initialize distances to infinity for all nodes except start
    distances: Dict[str, float] = {node: float("inf") for node in graph.nodes}
    distances[start] = 0.0

    # Dictionary to reconstruct the path: node -> its predecessor
    parents: Dict[str, Optional[str]] = {node: None for node in graph.nodes}

    # Priority queue stores tuples of: (tentative_cost, node_name)
    # The heap sort order is determined by tentative_cost (first element of tuple)
    pq: List[Tuple[float, str]] = [(0.0, start)]
    
    # Counter to track how many nodes are popped (useful to show heap performance)
    nodes_popped_count = 0

    while pq:
        cost, current = heapq.heappop(pq)
        nodes_popped_count += 1

        # Early exit optimization: if we popped the destination, 
        # we have found the absolute shortest path to it.
        if current == end:
            break

        # Stale heap entry filter: if we found a shorter path to this node 
        # in a subsequent update, discard this outdated cost pop.
        if cost > distances[current]:
            continue

        for edge in graph.get_neighbors(current):
            neighbor = edge.target
            # Get edge weight depending on optimization criteria
            weight = edge.get_weight(optimize_by)
            new_cost = cost + weight

            # Relaxation step: if new path is shorter than known path to neighbor
            if new_cost < distances[neighbor]:
                distances[neighbor] = new_cost
                parents[neighbor] = current
                heapq.heappush(pq, (new_cost, neighbor))

    # Path reconstruction
    if distances[end] == float("inf"):
        return None, float("inf"), nodes_popped_count

    path = []
    curr = end
    while curr is not None:
        path.append(curr)
        curr = parents[curr]
    
    path.reverse()  # Reverse path to get source -> destination order

    return path, distances[end], nodes_popped_count
