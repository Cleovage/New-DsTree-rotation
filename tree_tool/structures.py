from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, List, Optional, cast

from .nodes import NodeState, RotationStep, TreeNode


def _snapshot_positions(root: Optional[TreeNode]) -> List[NodeState]:
    """Create a deterministic snapshot of the current tree structure."""

    if not root:
        return []

    order: List[int] = []

    def _inorder(node: Optional[TreeNode]) -> None:
        if not node:
            return
        _inorder(node.left)
        order.append(node.key)
        _inorder(node.right)

    _inorder(root)
    pos_map = {key: idx for idx, key in enumerate(order)}

    snapshot: List[NodeState] = []

    def _collect(node: Optional[TreeNode], depth: int, parent: Optional[int]) -> None:
        if not node:
            return
        snapshot.append(
            NodeState(
                key=node.key,
                parent=parent,
                left=node.left.key if node.left else None,
                right=node.right.key if node.right else None,
                depth=depth,
                position=float(pos_map[node.key]),
            )
        )
        _collect(node.left, depth + 1, node.key)
        _collect(node.right, depth + 1, node.key)

    _collect(root, 0, None)
    return snapshot


@dataclass
class MutationResult:
    """Represents the outcome of a tree mutation."""

    steps: List[RotationStep]
    success: bool
    metadata: Optional[dict[str, object]] = None


class BinarySearchTree:
    """Binary Search Tree supporting manual rotations for visualization."""

    def __init__(self) -> None:
        self.root: Optional[TreeNode] = None

    # ------------------------------------------------------------------
    # Core helpers
    # ------------------------------------------------------------------
    def _find(self, key: int) -> Optional[TreeNode]:
        node = self.root
        while node:
            if key < node.key:
                node = node.left
            elif key > node.key:
                node = node.right
            else:
                return node
        return None

    def _replace_parent_child(
        self, parent: Optional[TreeNode], old_child: Optional[TreeNode], new_child: Optional[TreeNode]
    ) -> None:
        if parent is None:
            self.root = new_child
            if new_child:
                new_child.parent = None
            return
        if parent.left is old_child:
            parent.left = new_child
        elif parent.right is old_child:
            parent.right = new_child
        if new_child:
            new_child.parent = parent

    def _update_upwards(self, node: Optional[TreeNode]) -> None:
        while node:
            node.update_height()
            node = node.parent

    def _record(self, steps: List[RotationStep], description: str) -> None:
        steps.append(RotationStep(description=description, nodes=_snapshot_positions(self.root)))

    # ------------------------------------------------------------------
    # Public operations
    # ------------------------------------------------------------------
    def insert(self, key: int) -> MutationResult:
        steps: List[RotationStep] = []
        if self.root is None:
            self.root = TreeNode(key)
            steps.append(RotationStep(f"Inserted root {key}", _snapshot_positions(self.root)))
            return MutationResult(steps=steps, success=True, metadata={"inserted": key})

        node = self.root
        parent: Optional[TreeNode] = None
        direction: Optional[str] = None
        while node:
            parent = node
            if key < node.key:
                node = node.left
                direction = "left"
            elif key > node.key:
                node = node.right
                direction = "right"
            else:
                steps.append(RotationStep(f"Key {key} already present; no insertion", _snapshot_positions(self.root)))
                return MutationResult(steps=steps, success=False, metadata={"inserted": key})
        assert parent is not None and direction is not None
        new_node = TreeNode(key=key, parent=parent)
        if direction == "left":
            parent.left = new_node
        else:
            parent.right = new_node
        self._update_upwards(parent)
        self._record(steps, f"Inserted {key} as {direction} child of {parent.key}")
        return MutationResult(steps=steps, success=True, metadata={"inserted": key})

    def delete(self, key: int) -> MutationResult:
        steps: List[RotationStep] = []
        node = self._find(key)
        if node is None:
            steps.append(RotationStep(f"Key {key} not found", _snapshot_positions(self.root)))
            return MutationResult(steps, False, metadata={"deleted": key})

        self._record(steps, f"Deleting {key}")
        if node.left and node.right:
            successor = self._min(node.right)
            assert successor is not None
            node.key = successor.key
            node = successor

        replacement = node.left if node.left else node.right
        parent_key = node.parent.key if node.parent else None
        self._replace_parent_child(node.parent, node, replacement)
        self._update_upwards(node.parent)
        self._record(steps, f"Deleted {key}")
        return MutationResult(steps=steps, success=True, metadata={"deleted": key, "rebalance_start": parent_key})

    def perform_rotation(self, key: int, rotation_type: str) -> MutationResult:
        steps: List[RotationStep] = []
        node = self._find(key)
        if node is None:
            steps.append(RotationStep(f"Node {key} not found", _snapshot_positions(self.root)))
            return MutationResult(steps, False, metadata={"rotation": rotation_type, "pivot": key})

        rotation_map: dict[str, Callable[[TreeNode, List[RotationStep]], Optional[TreeNode]]] = {
            "left": self._rotate_left,
            "right": self._rotate_right,
            "left-right": self._rotate_left_right,
            "right-left": self._rotate_right_left,
        }
        rotation_type = rotation_type.lower()
        if rotation_type not in rotation_map:
            steps.append(RotationStep(f"Unsupported rotation '{rotation_type}'", _snapshot_positions(self.root)))
            return MutationResult(steps, False, metadata={"rotation": rotation_type, "pivot": key})

        self._record(steps, f"Before {rotation_type} rotation at {key}")
        new_root = rotation_map[rotation_type](node, steps)
        if new_root is None:
            steps.append(RotationStep(f"Rotation '{rotation_type}' could not be applied", _snapshot_positions(self.root)))
            return MutationResult(steps, False, metadata={"rotation": rotation_type, "pivot": key})

        self._update_upwards(new_root)
        self._record(steps, f"After {rotation_type} rotation at {key}")
        return MutationResult(steps, True, metadata={"rotation": rotation_type, "pivot": key})

    # ------------------------------------------------------------------
    # Traversal utilities
    # ------------------------------------------------------------------
    def inorder(self) -> List[int]:
        result: List[int] = []

        def _rec(node: Optional[TreeNode]) -> None:
            if not node:
                return
            _rec(node.left)
            result.append(node.key)
            _rec(node.right)

        _rec(self.root)
        return result

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _min(self, node: Optional[TreeNode]) -> Optional[TreeNode]:
        while node and node.left:
            node = node.left
        return node

    # ------------------------------------------------------------------
    # Rotations
    # ------------------------------------------------------------------
    def _rotate_left(self, node: TreeNode, steps: List[RotationStep]) -> Optional[TreeNode]:
        pivot = node.right
        if pivot is None:
            return None
        steps.append(RotationStep(f"Pivot {pivot.key} becomes new parent of {node.key}", _snapshot_positions(self.root)))
        node.right = pivot.left
        if pivot.left:
            pivot.left.parent = node
        pivot.parent = node.parent
        self._replace_parent_child(node.parent, node, pivot)
        pivot.left = node
        node.parent = pivot
        node.update_height()
        pivot.update_height()
        return pivot

    def _rotate_right(self, node: TreeNode, steps: List[RotationStep]) -> Optional[TreeNode]:
        pivot = node.left
        if pivot is None:
            return None
        steps.append(RotationStep(f"Pivot {pivot.key} becomes new parent of {node.key}", _snapshot_positions(self.root)))
        node.left = pivot.right
        if pivot.right:
            pivot.right.parent = node
        pivot.parent = node.parent
        self._replace_parent_child(node.parent, node, pivot)
        pivot.right = node
        node.parent = pivot
        node.update_height()
        pivot.update_height()
        return pivot

    def _rotate_left_right(self, node: TreeNode, steps: List[RotationStep]) -> Optional[TreeNode]:
        if node.left is None:
            return None
        self._record(steps, f"Intermediate: left rotation on {node.left.key}")
        self._rotate_left(node.left, steps)
        self._record(steps, f"Intermediate tree after rotating left child {node.left.key if node.left else 'N/A'}")
        return self._rotate_right(node, steps)

    def _rotate_right_left(self, node: TreeNode, steps: List[RotationStep]) -> Optional[TreeNode]:
        if node.right is None:
            return None
        self._record(steps, f"Intermediate: right rotation on {node.right.key}")
        self._rotate_right(node.right, steps)
        self._record(steps, f"Intermediate tree after rotating right child {node.right.key if node.right else 'N/A'}")
        return self._rotate_left(node, steps)


class AVLTree(BinarySearchTree):
    """Self-balancing AVL tree built atop the binary search tree."""

    def insert(self, key: int) -> MutationResult:
        result = super().insert(key)
        if not result.success:
            return result
        node = self._find(key)
        if node:
            result.steps.extend(self._rebalance_upwards(node))
        return result

    def delete(self, key: int) -> MutationResult:
        result = super().delete(key)
        if not result.success:
            return result
        ancestor_key: Optional[int] = None
        if result.metadata and isinstance(result.metadata.get("rebalance_start"), int):
            ancestor_key = cast(int, result.metadata["rebalance_start"])
        ancestor = self._find(ancestor_key) if ancestor_key is not None else self.root
        if ancestor:
            result.steps.extend(self._rebalance_upwards(ancestor))
        return result

    def _rebalance_upwards(self, node: TreeNode) -> List[RotationStep]:
        steps: List[RotationStep] = []
        current = node
        while current:
            current.update_height()
            balance = current.balance_factor()
            if balance > 1:
                if current.left and current.left.balance_factor() < 0:
                    self._record(steps, f"Left-right case at {current.key}")
                    self._rotate_left(current.left, steps)
                self._record(steps, f"Right rotation to fix heavy left subtree at {current.key}")
                self._rotate_right(current, steps)
            elif balance < -1:
                if current.right and current.right.balance_factor() > 0:
                    self._record(steps, f"Right-left case at {current.key}")
                    self._rotate_right(current.right, steps)
                self._record(steps, f"Left rotation to fix heavy right subtree at {current.key}")
                self._rotate_left(current, steps)
            current = current.parent
        if steps:
            steps.append(RotationStep("AVL rebalance complete", _snapshot_positions(self.root)))
        return steps
