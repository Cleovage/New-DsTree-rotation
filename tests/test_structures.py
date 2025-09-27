import unittest
from typing import List

from tree_tool.structures import AVLTree, BinarySearchTree


class BinarySearchTreeTests(unittest.TestCase):
    def test_insert_inorder(self) -> None:
        tree = BinarySearchTree()
        for value in [50, 30, 70, 20, 40, 60, 80]:
            result = tree.insert(value)
            self.assertTrue(result.success)
        self.assertEqual(tree.inorder(), [20, 30, 40, 50, 60, 70, 80])

    def test_left_rotation(self) -> None:
        tree = BinarySearchTree()
        for value in [10, 5, 15, 12, 20]:
            tree.insert(value)
        result = tree.perform_rotation(10, "left")
        self.assertTrue(result.success)
        self.assertEqual(tree.root.key if tree.root else None, 15)
        self.assertEqual(tree.root.right.key if tree.root and tree.root.right else None, 20)
        self.assertEqual(tree.root.left.key if tree.root and tree.root.left else None, 10)
        self.assertEqual(tree.root.left.right.key if tree.root and tree.root.left and tree.root.left.right else None, 12)

    def test_left_right_rotation(self) -> None:
        tree = BinarySearchTree()
        for value in [30, 10, 20]:
            tree.insert(value)
        result = tree.perform_rotation(30, "left-right")
        self.assertTrue(result.success)
        self.assertEqual(tree.root.key if tree.root else None, 20)
        self.assertEqual(tree.root.left.key if tree.root and tree.root.left else None, 10)
        self.assertEqual(tree.root.right.key if tree.root and tree.root.right else None, 30)


class AVLTreeTests(unittest.TestCase):
    def test_auto_balance_on_insert(self) -> None:
        tree = AVLTree()
        for value in [10, 20, 30]:
            tree.insert(value)
        self.assertEqual(tree.root.key if tree.root else None, 20)
        heights: List[int] = []
        self._collect_heights(tree.root, heights)
        if heights:
            self.assertTrue(max(heights) - min(heights) <= 1)

    def test_delete_rebalance(self) -> None:
        tree = AVLTree()
        for value in [40, 20, 60, 10, 30, 50, 70]:
            tree.insert(value)
        tree.delete(10)
        tree.delete(30)
        self.assertEqual(tree.inorder(), [20, 40, 50, 60, 70])
        self.assertTrue(self._is_balanced(tree.root))

    def _collect_heights(self, node, target: List[int]) -> None:
        if node is None:
            return
        target.append(node.height)
        self._collect_heights(node.left, target)
        self._collect_heights(node.right, target)

    def _is_balanced(self, node):
        if node is None:
            return True
        left_height = node.left.height if node.left else 0
        right_height = node.right.height if node.right else 0
        if abs(left_height - right_height) > 1:
            return False
        return self._is_balanced(node.left) and self._is_balanced(node.right)


if __name__ == "__main__":
    unittest.main()
