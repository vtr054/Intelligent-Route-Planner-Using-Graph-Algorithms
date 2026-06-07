# Interview Preparation Guide - Graph Algorithms & Route Planning

This guide contains crucial interview preparation materials tailored for roles in **Software Engineering (DSA)**, **Backend Development**, **Logistics Tech (Uber/Swiggy/Zomato/Amazon)**, and **Maps & Navigation (Google Maps/Apple Maps/TomTom)**.

---

## 1. Graph Representations: Adjacency List vs. Adjacency Matrix
### Question:
Why did you choose an **Adjacency List** to represent the city map instead of an **Adjacency Matrix**? What are the space and time trade-offs?

### Answer:
* **Road Network Characteristics:** Physical road networks are highly **sparse graphs**. In a sparse graph, the number of edges ($E$) is much smaller than the maximum possible number of edges ($V^2$). In a typical city road network, most intersections (nodes) connect to only 2 to 4 roads (edges). Therefore, $E \approx cV$ (where $c$ is a small constant), which means $E = O(V)$.
* **Space Trade-off:**
  * **Adjacency Matrix:** Requires $O(V^2)$ memory space regardless of edge density. For a city with 100,000 intersections, a matrix would require $100,000 \times 100,000 = 10 \text{ billion}$ entries, most of which would be $0$ or $\infty$.
  * **Adjacency List:** Consumes only $O(V + E)$ memory. It only stores existing connections, which is extremely memory efficient.
* **Time Trade-off:**
  * **Finding Neighbors:** Finding all neighbors of a node takes $O(V)$ in a matrix (scanning a whole row) but only $O(\text{degree}(u))$ in an adjacency list (direct access to neighbor list).
  * **Checking Edge Existence:** Checking if road $(u, v)$ exists takes $O(1)$ in a matrix, but $O(\text{degree}(u))$ in an adjacency list. Because our routing algorithms (BFS/Dijkstra) rely heavily on retrieving neighbors, the adjacency list is far superior.

---

## 2. Dijkstra's Algorithm Complexity Analysis
### Question:
Explain the time and space complexity of your Dijkstra implementation. How does a Priority Queue (Min-Heap) optimize it?

### Answer:
* **Without Min-Heap (Naive Array Implementation):**
  * In each iteration, we perform a linear scan to find the unvisited node with the minimum tentative distance. This takes $O(V)$ time.
  * We repeat this search $V$ times: $O(V^2)$.
  * For every node, we relax its outgoing edges. The relaxation step takes $O(1)$ per edge, summing to $O(E)$ across the entire run.
  * **Total Time Complexity:** $O(V^2 + E) = O(V^2)$ (since $E \le V^2$).
* **With Min-Heap (Our Implementation):**
  * Instead of a linear scan, we extract the minimum element from the Min-Heap. This takes $O(\log V)$ time, repeated up to $V$ times: $O(V \log V)$.
  * For every edge relaxation, we might push a new entry into the heap. Pushing a value to the heap takes $O(\log V)$ time. Since we can have at most $E$ pushes, this takes $O(E \log V)$.
  * **Total Time Complexity:** $O((V + E) \log V)$. For sparse graphs where $E = O(V)$, this reduces to $O(V \log V)$, which is significantly faster than $O(V^2)$.
* **Space Complexity:**
  * The space complexity is $O(V + E)$. The graph adjacency list occupies $O(V + E)$, the `distances` and `parents` maps occupy $O(V)$ each, and the priority queue holds at most $E$ entries: $O(V + E)$.

---

## 3. Breadth-First Search (BFS) vs. Depth-First Search (DFS)
### Question:
Under what circumstances is BFS preferred over DFS for pathfinding, and vice-versa?

### Answer:
* **BFS Characteristics:**
  * BFS explores level-by-level (radiating outwards).
  * **Shortest Path Guarantee:** For **unweighted graphs** (or graphs where every edge has a weight of 1), BFS is guaranteed to find the path with the **fewest edge connections (minimum hops)**.
  * **Use Case:** Finding the shortest route when we only care about minimizing transit transfers (e.g. minimizing flight layovers or subway line changes) rather than actual geographic distance.
* **DFS Characteristics:**
  * DFS goes as deep as possible before backtracking.
  * **No Shortest Path Guarantee:** It may find a highly circuitous path.
  * **Use Case:** Excellent for connectivity checks (is it possible to go from A to B?), topological sorting (scheduling tasks with dependencies), and cycle detection. It requires less memory than BFS if the graph is very wide, but can suffer from recursion stack overflow on deep paths (which is why we implemented it iteratively).

---

## 4. Handling Negative Edge Weights in Routing
### Question:
Can Dijkstra's algorithm handle negative edge weights? Why or why not? What alternatives exist?

### Answer:
* **No, Dijkstra cannot handle negative edge weights.**
* **The Reason:** Dijkstra is a **greedy algorithm**. It assumes that once a node is popped from the priority queue, its shortest path from the source has been finalized and cannot be reduced by visiting subsequent edges. 
  * If a graph contains negative weights, this assumption is violated because a longer path of positive edges might be significantly reduced later by traversing a negative edge. This leads to incorrect paths or infinite loops.
* **Alternatives:**
  * **Bellman-Ford Algorithm:** Solves the single-source shortest path problem on graphs with negative weights. It iteratively relaxes all edges $V-1$ times. It has a time complexity of $O(V \cdot E)$. It can also detect negative weight cycles.
  * **Floyd-Warshall Algorithm:** Solves all-pairs shortest path queries, handling negative edges, in $O(V^3)$ time.

---

## 5. Dynamic Weights and Congestion Factor
### Question:
How did you implement traffic congestion, and how does this affect Dijkstra's pathfinding?

### Answer:
* We modeled the edge cost dynamically as:
  $$\text{Weight} = \text{Travel Time} = \left(\frac{\text{Distance}}{\text{Speed Limit}}\right) \times \text{Congestion Factor} \times 60 \text{ minutes}$$
* By altering the `congestion_factor` on specific edges, the cost of those edges increases. When Dijkstra runs with `optimize_by="time"`, it will dynamically penalize congested roads. 
* If the cost of a congested road exceeds the cumulative cost of taking alternative, traffic-free back roads, Dijkstra’s algorithm automatically route-corrects, yielding a path that is physically longer but faster in time. This replicates the real-world behavior of GPS systems.

---

## 6. System Architecture & Scalability Challenges
### Question:
A raw Dijkstra query takes $O((V+E)\log V)$. If you deploy this to map a continent with 200 million nodes, a single query could take several seconds. How do companies like Google Maps scale this to run in milliseconds?

### Answer:
In production systems, raw Dijkstra is never run on the entire global graph. They utilize advanced optimization heuristics and precomputation:
1. **Contraction Hierarchies (CH):** Roads are ordered by importance (highways vs. local roads). The graph is preprocessed by adding "shortcut" edges bypassing less important nodes. At query time, the search only looks "upward" through the hierarchy, reducing the search space from millions of nodes to a few hundred.
2. **A* Search with Landmarks (ALT):** A* uses a heuristic function to direct the search toward the destination, reducing the search space from a circular wave to a narrow cone.
3. **Graph Partitioning (Multi-Level Routing):** The map is divided into regions (countries, states). Long-distance routing computes paths between border gateways, treating entire states as single macro-nodes, and only switches to high-density local graphs at the start and end of the trip.
4. **Hub Labeling:** For transit networks, query tables are precomputed for specific "hubs" allowing $O(1)$ lookups.
