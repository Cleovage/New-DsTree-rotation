from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class NodeState:
    """Serializable snapshot of a tree node for animation purposes."""

    key: int
    parent: Optional[int]
    left: Optional[int]
    right: Optional[int]
    depth: int
    position: float = 0.0


@dataclass
class RotationStep:
    """Represents a single conceptual step during a rotation or mutation."""

    description: str
    nodes: List[NodeState] = field(default_factory=list)


@dataclass
class TreeNode:
    """A mutable binary tree node."""

    key: int
    left: Optional[TreeNode] = None
    right: Optional[TreeNode] = None
    parent: Optional[TreeNode] = None
    height: int = 1

    def update_height(self) -> None:
        left_height = self.left.height if self.left else 0
        right_height = self.right.height if self.right else 0
        self.height = max(left_height, right_height) + 1

    def balance_factor(self) -> int:
        left_height = self.left.height if self.left else 0
        right_height = self.right.height if self.right else 0
        return left_height - right_height
