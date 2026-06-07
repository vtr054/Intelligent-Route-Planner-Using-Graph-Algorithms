# Intelligent Route Planner Using Graph Algorithms

An industry-oriented, modular Data Structures and Algorithms (DSA) project written in Python. This project models a city road network as a weighted graph, applying **Breadth-First Search (BFS)**, **Depth-First Search (DFS)**, and **Dijkstra's Algorithm** to calculate optimal paths based on physical distance and dynamic, real-time traffic travel times. 

It includes an interactive command-line interface (CLI) and exports graph visualizations highlighting the computed shortest routes using `networkx` and `matplotlib`.

---

## 📖 Table of Contents
1. [Project Overview](#-project-overview)
2. [Problem Statement](#-problem-statement)
3. [DSA Concepts Demonstrated](#-dsa-concepts-demonstrated)
4. [Algorithm Workflows](#-algorithm-workflows)
5. [Key Features](#-key-features)
6. [Folder Structure](#-folder-structure)
7. [Installation & Setup](#-installation--setup)
8. [How to Run & Sample Outputs](#-how-to-run--sample-outputs)
9. [Interview Preparation](#-interview-preparation)
10. [Learning Outcomes](#-learning-outcomes)

---

## 🗺️ Project Overview

In logistics, delivery dispatching (e.g., Swiggy, Zomato, FedEx), and ride-sharing networks (e.g., Uber, Ola), route optimization is critical to reducing transit costs and improving efficiency. 

This project simulates a navigation engine. It reads landmark positions (nodes) and interconnecting streets (edges) from a JSON dataset. It allows the user to run pathfinding queries, simulate traffic congestion spikes dynamically, and visualize the output map with the optimized path highlighted in green.

---

## ⚠️ Problem Statement

Finding the shortest physical route between two locations is often not the fastest route. In real-world cities:
* **Speed Limits** vary across roads (highways vs. local lanes).
* **Traffic Congestion** dynamically slows down travel speeds.
* **One-Way Traffic** or narrow intersections restrict paths.

This project implements a routing engine that optimizes for two criteria:
1. **Shortest Distance:** Minimizes physical roadway length (km).
2. **Shortest Travel Time:** Computes the fastest path (mins) using:
   $$\text{Travel Time} = \frac{\text{Distance}}{\text{Speed Limit}} \times \text{Congestion Factor} \times 60$$

---

## 🧠 DSA Concepts Demonstrated

* **Graph Data Structure (Adjacency List):** Implemented using an object-oriented adjacency list (`Graph`, `Node`, `Edge` classes). Highly memory-efficient $O(V + E)$ compared to adjacency matrices $O(V^2)$ for sparse road networks.
* **Priority Queue / Binary Min-Heap:** Utilized Python’s `heapq` module to track minimum tentative distances in Dijkstra's algorithm, reducing search complexity from $O(V^2)$ to $O((V+E)\log V)$.
* **Breadth-First Search (BFS):** Implemented using a double-ended queue (`collections.deque`) to locate unweighted shortest paths (minimum road segments/transits).
* **Depth-First Search (DFS):** Implemented iteratively using a stack to check general network connectivity.
* **Path Reconstruction:** Implemented parent backtracking mapping to reverse predecessor pointers and reconstruct the route sequence from destination to source.

---

## 📈 Algorithm Workflows

### Dijkstra's Optimization Pipeline
```
Initialize distances array to Infinity (Start Node = 0)
Push (0, start_node) to Priority Queue (Min-Heap)
   │
   ▼
While Heap is not empty:
   Pop node 'u' with minimum tentative cost 'd'
   If 'u' is destination, Break (Early Exit Optimization)
   If 'd' is greater than known distance[u], Skip (Stale value)
      │
      ├─► For each neighbor 'v' of 'u':
      │      New Cost = distance[u] + weight(u, v)
      │      If New Cost < distance[v]:
      │         Update distance[v] = New Cost
      │         Set Parent[v] = u
      │         Push (New Cost, v) to Min-Heap
   ▼
Reconstruct path by traversing Parent pointers from destination back to source
```

---

## ✨ Key Features

1. **Object-Oriented Design:** Modularized architecture cleanly separating the graph representation, search solvers, visualization, and utility configurations.
2. **Double Metric Optimization:** Optimize paths for either minimum geographic distance or minimum travel time.
3. **Dynamic Traffic Simulator:** Trigger dynamic congestion multipliers on random roads to watch Dijkstra route-correct around traffic bottlenecks.
4. **Interactive Color CLI:** Standardized menu selection with numbered landmark select prompts, preventing spelling typos.
5. **Headless Graph Visualizations:** Automatically exports professional, high-resolution maps to `outputs/route_map.png` showing landmarks, street costs, traffic rates, and highlighting the optimal path.

---

## 📁 Folder Structure

```
Intelligent-Route-Planner-Graph-Algorithms/
│
├── data/
│   └── city_map.json       # City landmark coordinate & road network configuration
│
├── src/
│   ├── __init__.py         # Exposes classes for clean package imports
│   ├── graph.py            # Node, Edge, and Graph Adjacency List classes
│   ├── algorithms.py       # Custom BFS, DFS, and Dijkstra implementations
│   ├── visualizer.py       # NetworkX/Matplotlib plotting engine
│   └── utils.py            # Console output helpers & traffic simulators
│
├── outputs/                # Folder for saved route images
│   └── route_map.png       # Generated visualization file
│
├── docs/
│   └── interview_prep.md   # Advanced Graph Q&A guide for tech interviews
│
├── README.md               # Main project page (This file)
├── requirements.txt        # Third-party library dependencies
├── .gitignore              # Files to ignore (e.g. caches, venv)
└── main.py                 # Interactive program entry script
```

---

## ⚙️ Installation & Setup

### Requirements
* Python 3.8 or higher
* Pip (Python Package Installer)

### Installation Steps
1. **Navigate to the Project Directory:**
   ```bash
   cd "Intelligent Route Planner Using Graph Algorithms"
   ```

2. **Set up a Virtual Environment:**
   * **Windows:**
     ```powershell
     python -m venv .venv
     .venv\Scripts\Activate.ps1
     ```
   * **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

---

## 🚀 How to Run & Sample Outputs

Launch the interactive console menu:
```bash
python main.py
```

### Sample CLI Run: Plan Optimized Route
Selecting Option `[3]` prompts you to select landmarks:
```text
Available Landmarks:
  [1] Downtown
  [2] Uptown
  [3] Suburbs
  [4] TechPark
  [5] Airport
  [6] BusinessDistrict
  [7] IndustrialArea
  [8] Harbor

Select Source Landmark: 1
Select Destination Landmark: 5

Optimization Criteria:
  [1] Shortest Distance (minimize physical road length)
  [2] Shortest Travel Time (accounts for speed limits and traffic congestion)

Select optimization mode [1/2]: 2

Computing optimal route from Downtown to Airport (minimizing time)...

ROUTE SUMMARY:
------------------------------------------------------------
Step 1: Depart Downtown ➔ Arrive at Uptown
  Road Distance: 4.00 km | Speed Limit: 50 km/h
  Traffic: Smooth Traffic (1.2x) | Travel Time: 5.76 mins
Step 2: Depart Uptown ➔ Arrive at Airport
  Road Distance: 5.20 km | Speed Limit: 80 km/h
  Traffic: Smooth Traffic (1.0x) | Travel Time: 3.90 mins
------------------------------------------------------------
ROUTE TOTALS:
  Total Distance: 9.20 km
  Estimated Travel Time: 9.66 mins
  Average Congestion Factor: 1.10x
------------------------------------------------------------
✔ Route map successfully rendered and saved to:
  C:\Users\...\outputs\route_map.png
```

### Visual Output Result
The generated route image highlights the computed path in **green**, illustrating edge distances/congestions and landmark geographic positions:

![Sample Map Visualization](outputs/route_map.png)

---

## 🎓 Learning Outcomes

1. **Graph Modeling:** Learned how to translate physical world maps into mathematical graph representations.
2. **Algorithmic Selection:** Understood why Dijkstra is suited for weighted cost minimization, while BFS is suited for hop-count minimization.
3. **Complexity Engineering:** Understood the performance boost of utilizing a Min-Heap instead of iterating through list arrays.
4. **Dynamic Systems Programming:** Gained experience in modeling changing weights, representing active traffic telemetry feeds.
