"""
Intelligent Route Planner - Visualization Engine
This module uses NetworkX and Matplotlib to visualize the city map graph and highlight paths.
Uses a headless backend ('Agg') to ensure compatability in non-GUI terminal systems.
"""

import os
import matplotlib
# Use non-interactive backend to prevent GUI popups and allow clean headless execution
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
from typing import List, Optional
from .graph import Graph


def plot_graph(
    graph: Graph,
    path: Optional[List[str]] = None,
    optimize_by: str = "distance",
    save_path: str = "outputs/route_map.png",
) -> str:
    """
    Renders the city graph visually and highlights the computed route.
    Saves the output to save_path. Returns the absolute path of the output file.
    """
    # Create the output directory if it doesn't exist
    output_dir = os.path.dirname(save_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)

    # 1. Create a NetworkX DiGraph representation of our custom Graph
    G = nx.DiGraph()
    
    # Map node positions from Node coordinates (x, y)
    pos = {}
    for name, node in graph.nodes.items():
        G.add_node(name)
        pos[name] = (node.x, node.y)

    # Add edges to NetworkX
    for source in graph.adjacency_list:
        for edge in graph.adjacency_list[source]:
            G.add_edge(
                edge.source,
                edge.target,
                distance=edge.distance,
                speed=edge.speed_limit,
                congestion=edge.congestion_factor,
                time=edge.get_travel_time(),
            )

    # 2. Setup Figure dimensions
    plt.figure(figsize=(10, 8))
    plt.title(
        f"Intelligent Route Planner Map\n(Optimization Criterion: {optimize_by.capitalize()})",
        fontsize=14,
        fontweight="bold",
        pad=15,
    )

    # 3. Draw nodes
    nx.draw_networkx_nodes(
        G,
        pos,
        node_size=800,
        node_color="#00ADB5",  # Vibrant teal
        edgecolors="#222831",  # Dark border
        linewidths=1.5,
    )

    # Draw node labels
    nx.draw_networkx_labels(
        G,
        pos,
        font_size=9,
        font_family="sans-serif",
        font_weight="bold",
        font_color="#222831",
    )

    # 4. Prepare edge lists to draw path distinctively
    path_edges = []
    if path and len(path) > 1:
        for i in range(len(path) - 1):
            path_edges.append((path[i], path[i + 1]))

    all_edges = list(G.edges())
    # Regular edges are those not in the shortest path
    regular_edges = [edge for edge in all_edges if edge not in path_edges and (edge[1], edge[0]) not in path_edges]

    # Draw regular edges (thin, gray, bidirectional representation)
    nx.draw_networkx_edges(
        G,
        pos,
        edgelist=regular_edges,
        edge_color="#B2B2B2",
        width=1.5,
        arrows=False,
    )

    # Draw optimized route edges (thick, green, directed representation)
    if path_edges:
        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=path_edges,
            edge_color="#393E46",  # Dark base for outline
            width=5.5,
            arrows=True,
            arrowsize=20,
            arrowstyle="-|>",
        )
        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=path_edges,
            edge_color="#4E9F3D",  # Bright lime green
            width=3.5,
            arrows=True,
            arrowsize=18,
            arrowstyle="-|>",
        )

    # 5. Build edge weight labels
    edge_labels = {}
    for u, v, data in G.edges(data=True):
        # To make it readable, label with distance & congestion or travel time
        dist = data["distance"]
        congest = data["congestion"]
        time = data["time"]

        if optimize_by == "time":
            edge_labels[(u, v)] = f"{time:.1f} min\n({congest:.1f}x)"
        else:
            edge_labels[(u, v)] = f"{dist:.1f} km\n({congest:.1f}x)"

    # Draw edge labels
    nx.draw_networkx_edge_labels(
        G,
        pos,
        edge_labels=edge_labels,
        font_size=7.5,
        font_color="#393E46",
        label_pos=0.5,
    )

    # 6. Customize axes limits & hide borders
    ax = plt.gca()
    ax.set_facecolor("#EEEEEE")  # Light gray map canvas
    # Add a border around the map plot
    for spine in ax.spines.values():
        spine.set_edgecolor("#393E46")
        spine.set_linewidth(1.5)
        
    plt.tick_params(axis="both", which="both", bottom=False, top=False, left=False, right=False, labelbottom=False, labelleft=False)

    # 7. Add Legend manually
    # Standard dummy lines for legend keys
    regular_line = matplotlib.lines.Line2D([0], [0], color="#B2B2B2", linewidth=1.5, label="Standard Road Segment")
    path_line = matplotlib.lines.Line2D([0], [0], color="#4E9F3D", linewidth=3.5, label="Optimized Route Path")
    node_marker = matplotlib.lines.Line2D([0], [0], marker="o", color="w", markerfacecolor="#00ADB5", markeredgecolor="#222831", markersize=10, label="Landmark Intersection")
    
    plt.legend(handles=[node_marker, regular_line, path_line], loc="lower right", framealpha=0.9, edgecolor="#393E46")

    # 8. Save output plot
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()

    return os.path.abspath(save_path)
