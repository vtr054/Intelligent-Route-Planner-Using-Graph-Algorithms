"""
Intelligent Route Planner - Graph Representation
This module defines the Node, Edge, and Graph classes using an Adjacency List.
"""

from typing import Dict, List, Optional, Tuple


class Node:
    """Represents a geographic landmark or road intersection."""

    def __init__(self, name: str, x: float, y: float):
        self.name = name
        self.x = x  # X coordinate (e.g., longitude scale)
        self.y = y  # Y coordinate (e.g., latitude scale)

    def __repr__(self) -> str:
        return f"Node({self.name}, x={self.x}, y={self.y})"


class Edge:
    """Represents a road connecting two landmarks with weight parameters."""

    def __init__(
        self,
        source: str,
        target: str,
        distance: float,
        speed_limit: float,
        congestion_factor: float = 1.0,
    ):
        self.source = source
        self.target = target
        self.distance = distance  # Distance in kilometers
        self.speed_limit = speed_limit  # Speed limit in km/h
        self.congestion_factor = congestion_factor  # 1.0 = clear, >1.0 = traffic congestion

    def get_travel_time(self) -> float:
        """
        Calculates travel time in minutes.
        Formula: (Distance / Effective Speed) * 60 minutes
        Effective Speed = Speed Limit / Congestion Factor
        """
        effective_speed = self.speed_limit / max(self.congestion_factor, 0.1)
        # Avoid division by zero
        effective_speed = max(effective_speed, 1.0)  # Minimum speed of 1 km/h
        travel_time_hours = self.distance / effective_speed
        return travel_time_hours * 60.0

    def get_weight(self, optimize_by: str = "distance") -> float:
        """Returns the edge weight based on the optimization criteria."""
        if optimize_by == "time":
            return self.get_travel_time()
        return self.distance

    def __repr__(self) -> str:
        return (
            f"Edge({self.source} -> {self.target}, dist={self.distance}km, "
            f"speed={self.speed_limit}km/h, traffic={self.congestion_factor}x)"
        )


class Graph:
    """Represents the city map graph using an Adjacency List."""

    def __init__(self):
        self.nodes: Dict[str, Node] = {}
        self.adjacency_list: Dict[str, List[Edge]] = {}

    def add_node(self, name: str, x: float, y: float) -> None:
        """Adds a landmark node to the graph if it doesn't already exist."""
        if name not in self.nodes:
            self.nodes[name] = Node(name, x, y)
            self.adjacency_list[name] = []

    def add_edge(
        self,
        source: str,
        target: str,
        distance: float,
        speed_limit: float,
        congestion_factor: float = 1.0,
        bidirectional: bool = True,
    ) -> None:
        """Adds a road link edge between two nodes in the graph."""
        # Ensure endpoints exist
        if source not in self.nodes or target not in self.nodes:
            raise ValueError(
                f"Both source '{source}' and target '{target}' must be added to the graph as nodes first."
            )

        # Create directed edge source -> target
        edge = Edge(source, target, distance, speed_limit, congestion_factor)
        self.adjacency_list[source].append(edge)

        # If bidirectional, add target -> source edge
        if bidirectional:
            reverse_edge = Edge(
                target, source, distance, speed_limit, congestion_factor
            )
            self.adjacency_list[target].append(reverse_edge)

    def get_neighbors(self, node_name: str) -> List[Edge]:
        """Returns outgoing edges from the given node."""
        return self.adjacency_list.get(node_name, [])

    def get_edge(self, source: str, target: str) -> Optional[Edge]:
        """Finds and returns the edge object between source and target if it exists."""
        if source in self.adjacency_list:
            for edge in self.adjacency_list[source]:
                if edge.target == target:
                    return edge
        return None

    def update_congestion(
        self, source: str, target: str, new_congestion: float
    ) -> bool:
        """
        Updates the congestion factor of a road segment.
        If it's a bidirectional road, it updates both directions.
        Returns True if successful, False otherwise.
        """
        success = False
        # Update forward direction
        forward_edge = self.get_edge(source, target)
        if forward_edge:
            forward_edge.congestion_factor = max(new_congestion, 1.0)
            success = True

        # Update reverse direction
        reverse_edge = self.get_edge(target, source)
        if reverse_edge:
            reverse_edge.congestion_factor = max(new_congestion, 1.0)
            success = True

        return success

    def clear(self) -> None:
        """Clears all nodes and edges from the graph."""
        self.nodes.clear()
        self.adjacency_list.clear()

    def get_all_nodes(self) -> List[str]:
        """Returns a list of all node names in the graph."""
        return list(self.nodes.keys())

    def get_all_edges(self) -> List[Tuple[str, str, float, float, float]]:
        """Returns a list of unique edges in format (source, target, distance, speed_limit, congestion)."""
        seen = set()
        edges_list = []
        for node in self.adjacency_list:
            for edge in self.adjacency_list[node]:
                # To avoid duplicating bidirectional edges in the list representation
                pair = tuple(sorted([edge.source, edge.target]))
                if pair not in seen:
                    seen.add(pair)
                    edges_list.append(
                        (
                            edge.source,
                            edge.target,
                            edge.distance,
                            edge.speed_limit,
                            edge.congestion_factor,
                        )
                    )
        return edges_list
