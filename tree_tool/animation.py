from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Tuple

from .nodes import NodeState, RotationStep


@dataclass
class LayoutConfig:
    """Visual layout parameters for tree rendering."""

    width: int = 800
    level_height: int = 80
    horizontal_spacing: int = 80
    vertical_padding: int = 40
    horizontal_padding: int = 40


@dataclass
class LayoutPoint:
    key: int
    x: float
    y: float
    parent: Optional[int]


@dataclass 
class AnimatedLayoutPoint:
    """Extended layout point with animation properties."""
    key: int
    x: float
    y: float
    parent: Optional[int]
    target_x: float = 0.0
    target_y: float = 0.0
    start_x: float = 0.0
    start_y: float = 0.0
    animation_progress: float = 1.0  # 0.0 to 1.0
    is_new: bool = False
    is_highlighted: bool = False


def ease_in_out_cubic(t: float) -> float:
    """Cubic easing function for smooth animations."""
    if t < 0.5:
        return 4 * t * t * t
    else:
        return 1 - pow(-2 * t + 2, 3) / 2


def ease_out_back(t: float) -> float:
    """Back easing function for bouncy effect."""
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * pow(t - 1, 3) + c1 * pow(t - 1, 2)


class LayoutEngine:
    """Transforms logical node state into screen coordinates with animation support."""

    def __init__(self, config: Optional[LayoutConfig] = None) -> None:
        self.config = config or LayoutConfig()
        self._previous_layout: Dict[int, LayoutPoint] = {}

    def compute_points(self, nodes: Iterable[NodeState]) -> Dict[int, LayoutPoint]:
        node_list: List[NodeState] = list(nodes)
        if not node_list:
            return {}
        min_pos = min(node.position for node in node_list)
        max_pos = max(node.position for node in node_list)
        spread = max(max_pos - min_pos, 1.0)

        usable_width = max(self.config.width - 2 * self.config.horizontal_padding, self.config.horizontal_spacing)
        scale = usable_width / spread

        points: Dict[int, LayoutPoint] = {}
        for node in node_list:
            x = self.config.horizontal_padding + (node.position - min_pos) * scale
            y = self.config.vertical_padding + node.depth * self.config.level_height
            points[node.key] = LayoutPoint(key=node.key, x=x, y=y, parent=node.parent)
        
        self._previous_layout = points.copy()
        return points

    def compute_animated_points(self, nodes: Iterable[NodeState], 
                              previous_layout: Optional[Dict[int, LayoutPoint]] = None) -> Dict[int, AnimatedLayoutPoint]:
        """Compute layout points with animation data."""
        current_layout = self.compute_points(nodes)
        animated_points: Dict[int, AnimatedLayoutPoint] = {}
        
        for key, point in current_layout.items():
            # Check if node existed in previous layout
            if previous_layout and key in previous_layout:
                prev_point = previous_layout[key]
                animated_point = AnimatedLayoutPoint(
                    key=point.key,
                    x=point.x,
                    y=point.y,
                    parent=point.parent,
                    target_x=point.x,
                    target_y=point.y,
                    start_x=prev_point.x,
                    start_y=prev_point.y,
                    animation_progress=0.0,
                    is_new=False
                )
            else:
                # New node - animate from a fade-in position
                animated_point = AnimatedLayoutPoint(
                    key=point.key,
                    x=point.x,
                    y=point.y,
                    parent=point.parent,
                    target_x=point.x,
                    target_y=point.y,
                    start_x=point.x,
                    start_y=point.y - 50,  # Start slightly above
                    animation_progress=0.0,
                    is_new=True
                )
            
            animated_points[key] = animated_point
        
        return animated_points

    def interpolate_layout(self, animated_points: Dict[int, AnimatedLayoutPoint], 
                          progress: float, easing_func=ease_in_out_cubic) -> Dict[int, LayoutPoint]:
        """Interpolate between start and target positions."""
        result: Dict[int, LayoutPoint] = {}
        
        for key, apoint in animated_points.items():
            t = easing_func(min(1.0, max(0.0, progress)))
            
            # Interpolate position
            x = apoint.start_x + (apoint.target_x - apoint.start_x) * t
            y = apoint.start_y + (apoint.target_y - apoint.start_y) * t
            
            result[key] = LayoutPoint(
                key=apoint.key,
                x=x,
                y=y,
                parent=apoint.parent
            )
        
        return result


@dataclass
class AnimationFrame:
    description: str
    layout: Dict[int, LayoutPoint]
    animated_layout: Optional[Dict[int, AnimatedLayoutPoint]] = None
    frame_type: str = "normal"  # "normal", "highlight", "transition"
    highlighted_nodes: Optional[List[int]] = None


class SmoothAnimationSequence:
    """Enhanced animation sequence with smooth transitions between frames."""
    
    def __init__(self, steps: Iterable[RotationStep], layout_engine: Optional[LayoutEngine] = None) -> None:
        self._frames: List[AnimationFrame] = []
        self._smooth_frames: List[AnimationFrame] = []
        self._index = 0
        self._layout_engine = layout_engine or LayoutEngine()
        
        # Process steps into frames
        previous_layout: Optional[Dict[int, LayoutPoint]] = None
        
        for step in steps:
            layout = self._layout_engine.compute_points(step.nodes)
            
            # Create animated layout for smooth transitions
            if previous_layout:
                animated_layout = self._layout_engine.compute_animated_points(step.nodes, previous_layout)
            else:
                animated_layout = self._layout_engine.compute_animated_points(step.nodes)
            
            frame = AnimationFrame(
                description=step.description,
                layout=layout,
                animated_layout=animated_layout,
                frame_type="transition" if previous_layout else "normal"
            )
            
            self._frames.append(frame)
            previous_layout = layout.copy()
        
        # Generate smooth intermediate frames
        self._generate_smooth_frames()

    def _generate_smooth_frames(self) -> None:
        """Generate intermediate frames for smooth animation."""
        self._smooth_frames = []
        
        for i, frame in enumerate(self._frames):
            self._smooth_frames.append(frame)
            
            # Add intermediate frames for transitions
            if (i < len(self._frames) - 1 and 
                frame.animated_layout and 
                frame.frame_type == "transition"):
                
                # Generate 3 intermediate frames for smooth transition
                for step in range(1, 4):
                    progress = step / 4.0
                    intermediate_layout = self._layout_engine.interpolate_layout(
                        frame.animated_layout, progress
                    )
                    
                    intermediate_frame = AnimationFrame(
                        description=f"Transitioning... ({int(progress * 100)}%)",
                        layout=intermediate_layout,
                        frame_type="intermediate"
                    )
                    self._smooth_frames.append(intermediate_frame)

    def __len__(self) -> int:
        return len(self._smooth_frames)

    def current(self) -> Optional[AnimationFrame]:
        if not self._smooth_frames:
            return None
        return self._smooth_frames[self._index]

    def seek(self, index: int) -> Optional[AnimationFrame]:
        if not self._smooth_frames:
            return None
        self._index = max(0, min(index, len(self._smooth_frames) - 1))
        return self._smooth_frames[self._index]

    def step_forward(self) -> Optional[AnimationFrame]:
        if not self._smooth_frames:
            return None
        self._index = min(self._index + 1, len(self._smooth_frames) - 1)
        return self._smooth_frames[self._index]

    def step_backward(self) -> Optional[AnimationFrame]:
        if not self._smooth_frames:
            return None
        self._index = max(self._index - 1, 0)
        return self._smooth_frames[self._index]

    def frames(self) -> List[AnimationFrame]:
        return list(self._smooth_frames)


# Keep the original AnimationSequence for backward compatibility
class AnimationSequence:
    """Simple timeline structure for rotation animations."""

    def __init__(self, steps: Iterable[RotationStep], layout_engine: Optional[LayoutEngine] = None) -> None:
        self._frames: List[AnimationFrame] = []
        self._index = 0
        self._layout_engine = layout_engine or LayoutEngine()
        for step in steps:
            layout = self._layout_engine.compute_points(step.nodes)
            self._frames.append(AnimationFrame(description=step.description, layout=layout))

    def __len__(self) -> int:
        return len(self._frames)

    def current(self) -> Optional[AnimationFrame]:
        if not self._frames:
            return None
        return self._frames[self._index]

    def seek(self, index: int) -> Optional[AnimationFrame]:
        if not self._frames:
            return None
        self._index = max(0, min(index, len(self._frames) - 1))
        return self._frames[self._index]

    def step_forward(self) -> Optional[AnimationFrame]:
        if not self._frames:
            return None
        self._index = min(self._index + 1, len(self._frames) - 1)
        return self._frames[self._index]

    def step_backward(self) -> Optional[AnimationFrame]:
        if not self._frames:
            return None
        self._index = max(self._index - 1, 0)
        return self._frames[self._index]

    def frames(self) -> List[AnimationFrame]:
        return list(self._frames)
