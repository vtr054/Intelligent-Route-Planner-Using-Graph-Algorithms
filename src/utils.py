"""
Intelligent Route Planner - Utilities
This module provides helper utilities for file loading, color-coded console output,
live traffic simulation, and routing reports.
"""

import json
import random
from typing import List, Dict, Any, Tuple
from .graph import Graph

# ANSI Escape Sequences for terminal coloring
COLOR_RESET = "\033[0m"
COLOR_BOLD = "\033[1m"
COLOR_RED = "\033[91m"
COLOR_GREEN = "\033[92m"
COLOR_YELLOW = "\033[93m"
COLOR_BLUE = "\033[94m"
COLOR_CYAN = "\033[96m"


def print_title(text: str) -> None:
    """Prints a styled section header in the terminal."""
    print(f"\n{COLOR_BOLD}{COLOR_BLUE}=== {text} ==={COLOR_RESET}")


def print_success(text: str) -> None:
    """Prints a green success message."""
    print(f"{COLOR_GREEN}✔ {text}{COLOR_RESET}")


def print_error(text: str) -> None:
    """Prints a red error message."""
    print(f"{COLOR_RED}✘ Error: {text}{COLOR_RESET}")


def print_warning(text: str) -> None:
    """Prints a yellow warning message."""
    print(f"{COLOR_YELLOW}⚠ Warning: {text}{COLOR_RESET}")


def load_map_from_json(json_path: str, graph: Graph) -> bool:
    """
    Parses a JSON map configuration file and builds the graph.
    Clears the existing graph first.
    """
    try:
        graph.clear()
        with open(json_path, "r") as file:
            data: Dict[str, Any] = json.load(file)

        # 1. Load landmarks (nodes)
        for node_data in data.get("landmarks", []):
            graph.add_node(
                node_data["name"], float(node_data["x"]), float(node_data["y"])
            )

        # 2. Load roads (edges)
        for road_data in data.get("roads", []):
            graph.add_edge(
                source=road_data["source"],
                target=road_data["target"],
                distance=float(road_data["distance_km"]),
                speed_limit=float(road_data["speed_limit_kmh"]),
                congestion_factor=float(road_data.get("congestion_factor", 1.0)),
                bidirectional=True,  # Default city roads to bidirectional
            )
        return True
    except FileNotFoundError:
        print_error(f"Map configuration file not found at: {json_path}")
        return False
    except (json.JSONDecodeError, KeyError, ValueError) as err:
        print_error(f"Failed to parse JSON city map: {err}")
        return False


def simulate_traffic_spike(graph: Graph, num_roads: int = 3) -> List[Tuple[str, str, float]]:
    """
    Simulates high peak-hour traffic by randomly selecting a few roads
    and applying a high congestion multiplier (2.0 to 4.0).
    Returns a list of updated roads.
    """
    edges = graph.get_all_edges()
    if not edges:
        return []

    # Choose a subset of unique roads to congest
    num_to_select = min(num_roads, len(edges))
    congested_roads = random.sample(edges, num_to_select)
    updated_records = []

    for source, target, _, _, _ in congested_roads:
        # Generate congestion factor between 2.0 (heavy) and 4.0 (gridlock)
        spike_factor = round(random.uniform(2.0, 4.0), 1)
        graph.update_congestion(source, target, spike_factor)
        updated_records.append((source, target, spike_factor))

    return updated_records


def generate_route_summary(graph: Graph, path: List[str]) -> str:
    """
    Generates a descriptive text report detailing the step-by-step
    turn-by-turn directions, distances, times, and traffic conditions.
    """
    if not path or len(path) < 1:
        return f"{COLOR_RED}No route found.{COLOR_RESET}"

    if len(path) == 1:
        return f"Start and end locations are the same: {COLOR_BOLD}{path[0]}{COLOR_RESET}."

    report = []
    report.append(f"{COLOR_BOLD}{COLOR_CYAN}ROUTE SUMMARY:{COLOR_RESET}")
    report.append("-" * 60)

    total_distance = 0.0
    total_time_mins = 0.0
    congestions = []

    for i in range(len(path) - 1):
        u = path[i]
        v = path[i + 1]
        edge = graph.get_edge(u, v)

        if not edge:
            report.append(f"Road link between {u} and {v} is missing.")
            continue

        distance = edge.distance
        speed_limit = edge.speed_limit
        congestion = edge.congestion_factor
        travel_time = edge.get_travel_time()

        total_distance += distance
        total_time_mins += travel_time
        congestions.append(congestion)

        # Traffic descriptive tags
        if congestion <= 1.2:
            traffic_status = f"{COLOR_GREEN}Smooth Traffic (1.0x - 1.2x){COLOR_RESET}"
        elif congestion <= 2.0:
            traffic_status = f"{COLOR_YELLOW}Moderate Traffic ({congestion}x){COLOR_RESET}"
        else:
            traffic_status = f"{COLOR_RED}HEAVY TRAFFIC ({congestion}x - GRIDLOCK){COLOR_RESET}"

        report.append(
            f"Step {i + 1}: Depart {COLOR_BOLD}{u}{COLOR_RESET} ➔ Arrive at {COLOR_BOLD}{v}{COLOR_RESET}\n"
            f"  Road Distance: {distance:.2f} km | Speed Limit: {speed_limit:.0f} km/h\n"
            f"  Traffic: {traffic_status} | Travel Time: {travel_time:.2f} mins"
        )

    avg_congestion = sum(congestions) / len(congestions) if congestions else 1.0

    report.append("-" * 60)
    report.append(f"{COLOR_BOLD}ROUTE TOTALS:{COLOR_RESET}")
    report.append(f"  {COLOR_BOLD}Total Distance:{COLOR_RESET} {total_distance:.2f} km")
    
    # Format travel time nicely
    if total_time_mins >= 60.0:
        hours = int(total_time_mins // 60)
        mins = total_time_mins % 60
        time_str = f"{hours} hr {mins:.1f} mins"
    else:
        time_str = f"{total_time_mins:.2f} mins"

    report.append(f"  {COLOR_BOLD}Estimated Travel Time:{COLOR_RESET} {time_str}")
    report.append(f"  {COLOR_BOLD}Average Congestion Factor:{COLOR_RESET} {avg_congestion:.2f}x")
    report.append("-" * 60)

    return "\n".join(report)
