# 0/1 Knapsack Algorithm Comparator

<p align="center">
  <strong>Side-by-side comparison of Brute Force, Iterative DP, and Recursive DP for the 0/1 Knapsack Problem</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/GUI-PySide6%20(Qt6)-41CD52?style=flat-square&logo=qt&logoColor=white" alt="PySide6">
  <img src="https://img.shields.io/badge/Algorithms-Dynamic%20Programming-blue?style=flat-square" alt="Dynamic Programming">
</p>

A university Algorithms project comparing three classic solutions to the **0/1 Knapsack Problem** — measuring maximum value, selected items, wall-clock execution time, and peak traced memory via `tracemalloc` inside a dark-themed **PySide6** GUI.

## Screenshots

| Item & Capacity Input | Side-by-Side Comparison Output |
| :---: | :---: |
| ![Knapsack Input](docs/screenshots/knapsack-input.png) | ![Knapsack Output](docs/screenshots/knapsack-output.png) |

## Algorithms Compared

| Algorithm | Function | Time Complexity | Space Complexity |
|-----------|----------|-----------------|------------------|
| **Brute Force** | `bruteforce_knapsack` | $O(2^n)$ | $O(n)$ |
| **Iterative Dynamic Programming** | `iterative_dp_knapsack` | $O(n \cdot W)$ | $O(n \cdot W)$ |
| **Recursive DP (Memoized)** | `recursive_dp_knapsack` | $O(n \cdot W)$ | $O(n \cdot W)$ |

## Features

- **Dynamic Item Editor:** Add/remove items with custom weights and values, plus configurable knapsack capacity.
- **Live Benchmarking:** Measures execution time (`time.time()`) and peak memory (`tracemalloc`) for all three approaches.
- **Item Backtracking:** Displays exact selected items contributing to the optimal value.
- **Custom Accent Colors:** Select a theme accent color from the startup screen.

## Project Structure

```text
Algorithm/
├── KnapSack.py         # Core Brute Force, Iterative DP & Recursive DP implementations
├── GUI.py              # PySide6 desktop GUI with live time/memory benchmarking
├── run.py              # Combined runner / standalone script
└── docs/
    └── screenshots/    # Captured GUI previews
```

## Getting Started

```bash
pip install PySide6
python GUI.py
```

Or run the bundled comparison script:

```bash
python KnapSack.py
```
