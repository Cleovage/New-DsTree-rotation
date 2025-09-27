# Tree Rotational Interactive Tool

A desktop application built with Python and Tkinter for exploring binary search trees and AVL trees through interactive insertions, deletions, and manual rotations. Every operation is captured as an animation so you can step through each transformation frame-by-frame.

## Features

- **Binary Search Tree & AVL Tree modes** – switch between classic BST behavior and self-balancing AVL rebalancing.
- **Full rotation support** – trigger single rotations (left/right) or composite rotations (left-right/right-left) on demand.
- **Step-by-step animations** – inspect any mutation frame-by-frame using Prev/Next/Reset controls.
- **Interactive editing** – insert or delete one or more node values at once using comma-separated input.
- **Random tree generator** – seed the workspace with a randomized set of unique nodes for quick experimentation.

## Getting Started

### Prerequisites

- Python 3.10 or later (standard library only; no third-party dependencies required).

### Installation

1. Clone or download this repository.
2. (Optional) Create and activate a virtual environment.

### Launching the App

```powershell
python main.py
```

The main window includes:

- **Tree Type** selector: choose between BST and AVL behavior.
- **Values panel**: enter comma-separated integers, then press **Insert** or **Delete**.
- **Rotations panel**: specify a pivot value and trigger any supported rotation.
- **Random panel**: choose a node count and generate a fresh tree instantly.
- **Canvas**: displays the current tree structure and edges.
- **Animation controls**: use **Prev**, **Next**, and **Reset** to navigate the recorded frames for the latest operation.

When multiple values are applied (e.g., inserting several numbers), all frames appear in sequence so you can walk the entire process from the first change to the last.

## Running Tests

Automated unit tests cover insertion, rotations, and AVL balancing guarantees. Run them anytime with:

```powershell
python -m unittest
```

## Next Steps

- Highlight pivot nodes during rotations for extra clarity.
- Add playback controls for automated animation (play/pause with adjustable speed).
- Export or import saved tree configurations.
