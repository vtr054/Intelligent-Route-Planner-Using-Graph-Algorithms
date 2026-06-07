"""
Intelligent Route Planner Using Graph Algorithms
Main Application CLI Entry Point
"""

import os
import sys
from typing import List, Optional

# Add the workspace directory to the Python path to make sure src can be imported
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.graph import Graph
from src.algorithms import bfs, dfs, dijkstra
from src.utils import (
    COLOR_BOLD,
    COLOR_RESET,
    COLOR_GREEN,
    COLOR_YELLOW,
    COLOR_RED,
    COLOR_CYAN,
    COLOR_BLUE,
    print_title,
    print_success,
    print_error,
    print_warning,
    load_map_from_json,
    simulate_traffic_spike,
    generate_route_summary,
)
from src.visualizer import plot_graph

MAP_PATH = os.path.join("data", "city_map.json")


def select_landmark(graph: Graph, prompt: str) -> Optional[str]:
    """
    Displays a numbered list of available landmarks and prompts the user to select one.
    Returns the selected node name, or None if the user cancels or input is invalid.
    """
    nodes = graph.get_all_nodes()
    if not nodes:
        print_error("No landmarks loaded in the graph.")
        return None

    print(f"\nAvailable Landmarks:")
    for idx, node in enumerate(nodes, 1):
        print(f"  [{idx}] {node}")
    
    while True:
        choice = input(f"{prompt} (or enter name directly, 'q' to cancel): ").strip()
        if choice.lower() == 'q':
            return None

        # Check if selection is a number choice
        if choice.isdigit():
            idx = int(choice)
            if 1 <= idx <= len(nodes):
                return nodes[idx - 1]
            else:
                print_error(f"Selection must be between 1 and {len(nodes)}.")
                continue

        # Check if selection matches landmark name case-insensitively
        matched_node = next((n for n in nodes if n.lower() == choice.lower()), None)
        if matched_node:
            return matched_node

        print_error("Invalid landmark choice. Please select by number or type matching name.")


def run_dijkstra_routing(graph: Graph) -> None:
    """Handles Dijkstra pathfinding inputs, results, and visualization."""
    print_title("PLAN OPTIMIZED ROUTE (DIJKSTRA)")
    
    start = select_landmark(graph, "Select Source Landmark")
    if not start:
        return
        
    end = select_landmark(graph, f"Select Destination Landmark (from {start})")
    if not end:
        return

    if start == end:
        print_warning("Source and destination are identical. Distance = 0 km, Travel Time = 0 mins.")
        return

    print("\nOptimization Criteria:")
    print("  [1] Shortest Distance (minimize physical road length)")
    print("  [2] Shortest Travel Time (accounts for speed limits and traffic congestion)")
    
    optimize_choice = input("Select optimization mode [1/2]: ").strip()
    optimize_by = "time" if optimize_choice == "2" else "distance"

    print(f"\nComputing optimal route from {COLOR_BOLD}{start}{COLOR_RESET} to {COLOR_BOLD}{end}{COLOR_RESET} (minimizing {optimize_by})...")
    path, cost, popped = dijkstra(graph, start, end, optimize_by)

    if not path:
        print_error(f"No connection path exists between '{start}' and '{end}'.")
        return

    # Print route report
    report = generate_route_summary(graph, path)
    print("\n" + report)

    # Inform about Heap details
    print(f"{COLOR_YELLOW}Algorithm performance detail: popped {popped} nodes from priority queue.{COLOR_RESET}")

    # Generate visual graph map
    img_path = os.path.join("outputs", "route_map.png")
    print(f"\nGenerating spatial map rendering...")
    abs_path = plot_graph(graph, path, optimize_by, img_path)
    print_success(f"Route map successfully rendered and saved to: \n  {COLOR_BOLD}{abs_path}{COLOR_RESET}")


def run_path_comparison(graph: Graph) -> None:
    """Runs BFS and DFS algorithms and prints comparison analytics."""
    print_title("COMPARE PATH TRAVERSALS (BFS vs. DFS)")
    
    start = select_landmark(graph, "Select Source Landmark")
    if not start:
        return
        
    end = select_landmark(graph, f"Select Destination (from {start})")
    if not end:
        return

    if start == end:
        print_warning("Source and Destination are the same node.")
        return

    # Execute BFS
    bfs_path, bfs_visited = bfs(graph, start, end)
    # Execute DFS
    dfs_path, dfs_visited = dfs(graph, start, end)

    print(f"\n{COLOR_BOLD}Analysis Metrics Comparison:{COLOR_RESET}")
    print("-" * 65)
    print(f"| {'Metric':<18} | {'BFS Traversal':<20} | {'DFS Traversal':<18} |")
    print("-" * 65)
    
    # Path found status
    bfs_status = "FOUND" if bfs_path else "NOT FOUND"
    dfs_status = "FOUND" if dfs_path else "NOT FOUND"
    print(f"| {'Route Status':<18} | {bfs_status:<20} | {dfs_status:<18} |")
    
    # Path length (number of road segments)
    bfs_length = str(len(bfs_path) - 1) if bfs_path else "N/A"
    dfs_length = str(len(dfs_path) - 1) if dfs_path else "N/A"
    print(f"| {'Path Segments':<18} | {bfs_length:<20} | {dfs_length:<18} |")
    
    # Number of nodes visited
    print(f"| {'Nodes Explored':<18} | {bfs_visited:<20} | {dfs_visited:<18} |")
    print("-" * 65)

    if bfs_path:
        print(f"\n{COLOR_GREEN}BFS Path (Fewest road segment connections):{COLOR_RESET}")
        print(f"  {' ➔ '.join(bfs_path)}")
    else:
        print_error("No BFS path found.")

    if dfs_path:
        print(f"\n{COLOR_CYAN}DFS Path (First connected path discovered):{COLOR_RESET}")
        print(f"  {' ➔ '.join(dfs_path)}")
    else:
        print_error("No DFS path found.")


def view_city_network(graph: Graph) -> None:
    """Prints list of all vertices and connections in the graph adjacency list."""
    print_title("VIEW CITY LANDMARKS & CONNECTING ROADS")
    
    nodes = graph.get_all_nodes()
    if not nodes:
        print_warning("The city graph is currently empty. Please load map configuration first.")
        return

    print(f"Total Landmarks: {len(nodes)}")
    print(f"Total Road Segments: {len(graph.get_all_edges())}")
    print("\nList of Intersections and Roads:")
    print("-" * 70)
    for node_name in nodes:
        node = graph.nodes[node_name]
        neighbors = graph.get_neighbors(node_name)
        print(f"{COLOR_BOLD}{node_name}{COLOR_RESET} at coordinates ({node.x:.1f}, {node.y:.1f}) connects to:")
        if not neighbors:
            print("  (No outgoing connections)")
        for edge in neighbors:
            travel_time = edge.get_travel_time()
            # Congestion coloring
            if edge.congestion_factor <= 1.2:
                traffic_text = f"{COLOR_GREEN}{edge.congestion_factor:.1f}x traffic{COLOR_RESET}"
            elif edge.congestion_factor <= 2.0:
                traffic_text = f"{COLOR_YELLOW}{edge.congestion_factor:.1f}x traffic{COLOR_RESET}"
            else:
                traffic_text = f"{COLOR_RED}{edge.congestion_factor:.1f}x traffic (Congested){COLOR_RESET}"
                
            print(
                f"  ➔ {edge.target:<18} | Distance: {edge.distance:.1f} km | "
                f"Speed Limit: {edge.speed_limit:.0f} km/h | Time: {travel_time:.1f} mins ({traffic_text})"
            )
        print("-" * 70)


def trigger_traffic_simulation(graph: Graph) -> None:
    """Spikes traffic congestion factors on random roads and displays changes."""
    print_title("SIMULATE REAL-TIME TRAFFIC CONGESTION SPIKE")
    print("Simulating rush hour traffic gridlock conditions...")
    
    updated_roads = simulate_traffic_spike(graph, num_roads=3)
    if not updated_roads:
        print_error("Could not trigger simulation. Ensure graph edges are loaded.")
        return

    print_success("Traffic conditions updated for the following road links:")
    print("-" * 55)
    for u, v, factor in updated_roads:
        print(f"  {COLOR_BOLD}{u}{COLOR_RESET} ➔ {COLOR_BOLD}{v}{COLOR_RESET} congestion spiked to: {COLOR_RED}{factor:.1f}x{COLOR_RESET}")
    print("-" * 55)
    print_warning("Note: Run Dijkstra's optimization selecting 'Shortest Travel Time' to observe route updates.")


def reset_traffic_to_default(graph: Graph) -> None:
    """Reloads original default configurations for road congestion."""
    print_title("RESET TRAFFIC TO DEFAULT CONDITIONS")
    if load_map_from_json(MAP_PATH, graph):
        print_success("Road weights and congestion factors successfully reset to default JSON levels.")
    else:
        print_error("Failed to reset traffic configuration.")


def main() -> None:
    """Main execution loop for CLI."""
    graph = Graph()
    
    # Enable terminal colors on Windows cmd/powershell
    if os.name == 'nt':
        os.system('color')

    print(f"{COLOR_BOLD}{COLOR_CYAN}")
    print("=" * 65)
    print("      INTELLIGENT ROUTE PLANNER USING GRAPH ALGORITHMS       ")
    print("              Course Proof of Work Portfolio Project         ")
    print("=" * 65)
    print(COLOR_RESET)

    # Initial data load
    if load_map_from_json(MAP_PATH, graph):
        print_success("City map dataset successfully loaded from 'data/city_map.json' on start.")
    else:
        print_warning("No city map loaded. Please ensure 'data/city_map.json' exists and select menu option 1.")

    while True:
        print(f"\n{COLOR_BOLD}{COLOR_BLUE}--- APPLICATION MAIN MENU ---{COLOR_RESET}")
        print("  [1] Load / Reload City Map Configuration")
        print("  [2] View City Landmarks & Connected Roads")
        print("  [3] Plan Optimized Route (Dijkstra - Distance/Time)")
        print("  [4] Compare Path Traversals (BFS vs. DFS)")
        print("  [5] Simulate Real-Time Traffic Congestion Spike")
        print("  [6] Reset Traffic to Default Values")
        print("  [7] Exit Program")

        choice = input("\nEnter choice [1-7]: ").strip()

        if choice == "1":
            if load_map_from_json(MAP_PATH, graph):
                print_success(f"City map dataset reloaded successfully from '{MAP_PATH}'.")
        elif choice == "2":
            view_city_network(graph)
        elif choice == "3":
            run_dijkstra_routing(graph)
        elif choice == "4":
            run_path_comparison(graph)
        elif choice == "5":
            trigger_traffic_simulation(graph)
        elif choice == "6":
            reset_traffic_to_default(graph)
        elif choice == "7":
            print(f"\n{COLOR_GREEN}Thank you for using the Intelligent Route Planner! Safe travels.{COLOR_RESET}\n")
            break
        else:
            print_error("Invalid selection. Please input a number between 1 and 7.")


if __name__ == "__main__":
    main()
