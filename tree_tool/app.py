from __future__ import annotations

import math
import random
import tkinter as tk
from tkinter import ttk
import threading
import time
from typing import List, Optional, Dict, Tuple, Union

from .animation import AnimationFrame, AnimationSequence, SmoothAnimationSequence, LayoutConfig, LayoutEngine, LayoutPoint
from .nodes import RotationStep
from .structures import AVLTree, BinarySearchTree

# Modern color scheme and styling constants
CANVAS_WIDTH = 1000
CANVAS_HEIGHT = 650
NODE_RADIUS = 25
SELECTED_NODE_RADIUS = 28

# Modern color palette
BACKGROUND_COLOR = "#f8fafc"
CANVAS_BACKGROUND = "#ffffff"
PRIMARY_COLOR = "#3b82f6"
SECONDARY_COLOR = "#6366f1"
SUCCESS_COLOR = "#10b981"
WARNING_COLOR = "#f59e0b"
ERROR_COLOR = "#ef4444"
NEUTRAL_COLOR = "#64748b"

# Node colors with enhanced states
NODE_COLOR = "#3b82f6"
SELECTED_NODE_COLOR = "#6366f1"
HIGHLIGHTED_NODE_COLOR = "#10b981"
NEW_NODE_COLOR = "#f59e0b"
MODIFIED_NODE_COLOR = "#ef4444"
BALANCED_NODE_COLOR = "#8b5cf6"
HOVER_NODE_COLOR = "#06b6d4"
NODE_TEXT_COLOR = "white"
NODE_BORDER_COLOR = "#1e40af"
NODE_SHADOW_COLOR = "#e2e8f0"

# Edge colors with enhanced states
EDGE_COLOR = "#94a3b8"
HIGHLIGHTED_EDGE_COLOR = "#3b82f6"
SELECTED_EDGE_COLOR = "#6366f1"
THICK_EDGE_COLOR = "#1e40af"

# UI styling
BUTTON_PADDING = {"padx": 12, "pady": 6}
FRAME_PADDING = {"padx": 10, "pady": 8}
WIDGET_FONT = ("Segoe UI", 10)
TITLE_FONT = ("Segoe UI", 12, "bold")
NODE_FONT = ("Segoe UI", 11, "bold")


class TreeApp:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Advanced Tree Visualization Tool")
        self.root.geometry(f"{CANVAS_WIDTH + 60}x{CANVAS_HEIGHT + 280}")
        self.root.configure(bg=BACKGROUND_COLOR)
        
        # Configure modern styling
        self._setup_styles()

        self.tree_type = tk.StringVar(value="AVL")
        self.value_entry = None  # type: Optional[tk.Entry]
        self.rotation_entry = None  # type: Optional[tk.Entry]
        self.random_count_spin = None  # type: Optional[tk.Spinbox]
        self.status_var = tk.StringVar(value="Ready to visualize tree operations")
        self.canvas = None  # type: Optional[tk.Canvas]

        # Animation control variables
        self.is_playing = tk.BooleanVar(value=False)
        self.animation_speed = tk.DoubleVar(value=1.0)
        self.use_smooth_animations = tk.BooleanVar(value=True)
        self.animation_thread = None
        self.current_step_var = tk.StringVar(value="0")
        self.total_steps_var = tk.StringVar(value="0")
        
        # Visual state tracking
        self.selected_node = None  # type: Optional[int]
        self.highlighted_nodes = set()  # type: set[int]
        self.node_colors = {}  # type: Dict[int, str]
        self.recently_modified_nodes = set()  # type: set[int]
        self.pulse_nodes = set()  # type: set[int]  # Nodes to pulse/animate

        self.tree: BinarySearchTree = AVLTree()
        self.animation: Optional[Union[AnimationSequence, SmoothAnimationSequence]] = None
        self.layout_engine = LayoutEngine(LayoutConfig(
            width=CANVAS_WIDTH, 
            level_height=100, 
            horizontal_spacing=100,
            vertical_padding=50,
            horizontal_padding=50
        ))

        self._build_ui()
        self._setup_tooltips()
        self._setup_keyboard_shortcuts()
        
    def _setup_styles(self) -> None:
        """Configure modern ttk styles."""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Button styles
        style.configure('Modern.TButton', 
                       font=WIDGET_FONT,
                       padding=BUTTON_PADDING['pady'])
        
        style.configure('Primary.TButton', 
                       font=WIDGET_FONT,
                       background=PRIMARY_COLOR,
                       foreground='white')
        
        # Frame styles  
        style.configure('Card.TFrame',
                       background='white',
                       relief='solid',
                       borderwidth=1)
        
        # Label styles
        style.configure('Title.TLabel',
                       font=TITLE_FONT,
                       background='white')
        
        style.configure('Status.TLabel',
                       font=WIDGET_FONT,
                       background=BACKGROUND_COLOR)

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        """Build the modern, enhanced user interface."""
        # Main container with padding
        main_frame = ttk.Frame(self.root, style='Card.TFrame', padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Title header
        title_label = ttk.Label(main_frame, text="Advanced Tree Visualization Tool", 
                               style='Title.TLabel')
        title_label.pack(pady=(0, 15))

        # Controls section
        self._build_controls_section(main_frame)
        
        # Canvas section with frame
        self._build_canvas_section(main_frame)
        
        # Enhanced animation controls
        self._build_animation_controls(main_frame)
        
        # Status bar
        self._build_status_bar(main_frame)

    def _build_controls_section(self, parent: ttk.Frame) -> None:
        """Build the enhanced controls section."""
        controls_container = ttk.Frame(parent, style='Card.TFrame', padding=10)
        controls_container.pack(fill=tk.X, pady=(0, 15))

        # First row of controls
        controls_row1 = ttk.Frame(controls_container)
        controls_row1.pack(fill=tk.X, pady=(0, 10))

        # Tree type selection with modern styling
        type_frame = ttk.LabelFrame(controls_row1, text="Tree Type", padding=8)
        type_frame.pack(side=tk.LEFT, padx=(0, 15))
        
        ttk.Radiobutton(type_frame, text="Binary Search Tree", value="BST", 
                       variable=self.tree_type, command=self._on_tree_type_change).pack(anchor=tk.W, pady=2)
        ttk.Radiobutton(type_frame, text="AVL Tree (Self-balancing)", value="AVL", 
                       variable=self.tree_type, command=self._on_tree_type_change).pack(anchor=tk.W, pady=2)

        # Value operations
        value_frame = ttk.LabelFrame(controls_row1, text="Node Operations", padding=8)
        value_frame.pack(side=tk.LEFT, padx=(0, 15), fill=tk.Y)
        
        # Value input with placeholder styling
        input_container = ttk.Frame(value_frame)
        input_container.pack(fill=tk.X, pady=(0, 8))
        
        ttk.Label(input_container, text="Values (comma-separated):", 
                 font=("Segoe UI", 9)).pack(anchor=tk.W)
        self.value_entry = ttk.Entry(input_container, width=25, font=WIDGET_FONT)
        self.value_entry.insert(0, "50, 30, 70, 20, 80")
        self.value_entry.pack(fill=tk.X, pady=(2, 0))

        # Operation buttons with modern styling
        button_container = ttk.Frame(value_frame)
        button_container.pack(fill=tk.X)
        
        insert_btn = ttk.Button(button_container, text="Insert Nodes", 
                               style='Primary.TButton', command=self._on_insert)
        delete_btn = ttk.Button(button_container, text="Delete Nodes", 
                               style='Modern.TButton', command=self._on_delete)
        clear_btn = ttk.Button(button_container, text="Clear All", 
                              style='Modern.TButton', command=self._on_clear_all)
        
        insert_btn.pack(side=tk.LEFT, padx=(0, 5))
        delete_btn.pack(side=tk.LEFT, padx=(0, 5))
        clear_btn.pack(side=tk.LEFT)

        # Random generation with enhanced controls
        random_frame = ttk.LabelFrame(controls_row1, text="Random Generation", padding=8)
        random_frame.pack(side=tk.LEFT, padx=(0, 15))
        
        count_container = ttk.Frame(random_frame)
        count_container.pack(fill=tk.X, pady=(0, 8))
        
        ttk.Label(count_container, text="Node count:", font=("Segoe UI", 9)).pack(anchor=tk.W)
        self.random_count_spin = tk.Spinbox(count_container, from_=3, to=20, width=8, 
                                          font=WIDGET_FONT)
        self.random_count_spin.delete(0, tk.END)
        self.random_count_spin.insert(0, "8")
        self.random_count_spin.pack(pady=(2, 0))
        
        ttk.Button(random_frame, text="Generate Tree", style='Modern.TButton',
                  command=self._on_generate_random).pack(fill=tk.X)

        # Second row - Advanced operations
        controls_row2 = ttk.Frame(controls_container)
        controls_row2.pack(fill=tk.X)

        # Manual rotation controls
        rotation_frame = ttk.LabelFrame(controls_row2, text="Manual Rotations", padding=8)
        rotation_frame.pack(side=tk.LEFT, padx=(0, 15))
        
        pivot_container = ttk.Frame(rotation_frame)
        pivot_container.pack(fill=tk.X, pady=(0, 8))
        
        ttk.Label(pivot_container, text="Pivot node:", font=("Segoe UI", 9)).pack(anchor=tk.W)
        self.rotation_entry = ttk.Entry(pivot_container, width=12, font=WIDGET_FONT)
        self.rotation_entry.insert(0, "50")
        self.rotation_entry.pack(pady=(2, 0))

        # Rotation buttons in grid
        rot_buttons_frame = ttk.Frame(rotation_frame)
        rot_buttons_frame.pack(fill=tk.X)
        
        ttk.Button(rot_buttons_frame, text="↶ Left", width=12,
                  command=lambda: self._on_rotation("left")).grid(row=0, column=0, padx=(0, 3), pady=1)
        ttk.Button(rot_buttons_frame, text="↷ Right", width=12,
                  command=lambda: self._on_rotation("right")).grid(row=0, column=1, padx=(3, 0), pady=1)
        ttk.Button(rot_buttons_frame, text="↶↷ Left-Right", width=12,
                  command=lambda: self._on_rotation("left-right")).grid(row=1, column=0, padx=(0, 3), pady=1)
        ttk.Button(rot_buttons_frame, text="↷↶ Right-Left", width=12,
                  command=lambda: self._on_rotation("right-left")).grid(row=1, column=1, padx=(3, 0), pady=1)

    def _build_canvas_section(self, parent: ttk.Frame) -> None:
        """Build the enhanced canvas section."""
        canvas_frame = ttk.Frame(parent, style='Card.TFrame', padding=5)
        canvas_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        self.canvas = tk.Canvas(canvas_frame, width=CANVAS_WIDTH, height=CANVAS_HEIGHT, 
                               background=CANVAS_BACKGROUND, highlightthickness=2, 
                               highlightbackground=NEUTRAL_COLOR, relief='solid', borderwidth=1)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Mouse events for interactivity
        self.canvas.bind("<Button-1>", self._on_canvas_click)
        self.canvas.bind("<Motion>", self._on_canvas_hover)
        self.canvas.bind("<Leave>", self._on_canvas_leave)
        self.canvas.bind("<Button-3>", self._on_canvas_right_click)  # Right-click context menu

    def _build_animation_controls(self, parent: ttk.Frame) -> None:
        """Build enhanced animation controls."""
        animation_frame = ttk.Frame(parent, style='Card.TFrame', padding=10)
        animation_frame.pack(fill=tk.X, pady=(0, 10))

        # Animation progress and info
        progress_frame = ttk.Frame(animation_frame)
        progress_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(progress_frame, text="Animation Progress:", 
                 font=WIDGET_FONT).pack(side=tk.LEFT)
        
        step_info_frame = ttk.Frame(progress_frame)
        step_info_frame.pack(side=tk.RIGHT)
        
        ttk.Label(step_info_frame, text="Step:").pack(side=tk.LEFT)
        ttk.Label(step_info_frame, textvariable=self.current_step_var,
                 font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT, padx=(5, 0))
        ttk.Label(step_info_frame, text="/").pack(side=tk.LEFT, padx=(2, 2))
        ttk.Label(step_info_frame, textvariable=self.total_steps_var,
                 font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT)

        # Control buttons
        controls_frame = ttk.Frame(animation_frame)
        controls_frame.pack(fill=tk.X)

        # Navigation controls
        nav_frame = ttk.Frame(controls_frame)
        nav_frame.pack(side=tk.LEFT)
        
        ttk.Button(nav_frame, text="⏮ First", width=8,
                  command=self._on_reset_animation).pack(side=tk.LEFT, padx=(0, 3))
        ttk.Button(nav_frame, text="⏪ Prev", width=8,
                  command=self._on_prev_step).pack(side=tk.LEFT, padx=(0, 3))
        ttk.Button(nav_frame, text="⏩ Next", width=8,
                  command=self._on_next_step).pack(side=tk.LEFT, padx=(0, 3))
        ttk.Button(nav_frame, text="⏭ Last", width=8,
                  command=self._on_last_frame).pack(side=tk.LEFT)

        # Playback controls
        playback_frame = ttk.Frame(controls_frame)
        playback_frame.pack(side=tk.RIGHT)
        
        # Speed control
        speed_frame = ttk.Frame(playback_frame)
        speed_frame.pack(side=tk.LEFT, padx=(0, 15))
        
        ttk.Label(speed_frame, text="Speed:").pack(side=tk.LEFT)
        speed_scale = ttk.Scale(speed_frame, from_=0.2, to=3.0, 
                              variable=self.animation_speed, length=100, orient=tk.HORIZONTAL)
        speed_scale.pack(side=tk.LEFT, padx=(5, 5))
        ttk.Label(speed_frame, text="x").pack(side=tk.LEFT)
        
        # Play/Pause button
        self.play_button = ttk.Button(playback_frame, text="▶ Play", width=10,
                                     style='Primary.TButton', command=self._on_play_pause)
        self.play_button.pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(playback_frame, text="⏹ Reset", width=8,
                  command=self._on_reset_animation).pack(side=tk.LEFT, padx=(0, 10))
        
        # Animation settings
        settings_frame = ttk.Frame(playback_frame)
        settings_frame.pack(side=tk.LEFT)
        
        smooth_check = ttk.Checkbutton(settings_frame, text="Smooth animations", 
                                     variable=self.use_smooth_animations)
        smooth_check.pack(anchor=tk.W)

    def _build_status_bar(self, parent: ttk.Frame) -> None:
        """Build the status bar."""
        status_frame = ttk.Frame(parent, style='Card.TFrame', padding=8)
        status_frame.pack(fill=tk.X)
        
        ttk.Label(status_frame, text="Status:", font=WIDGET_FONT).pack(side=tk.LEFT)
        ttk.Label(status_frame, textvariable=self.status_var, 
                 font=WIDGET_FONT, foreground=PRIMARY_COLOR).pack(side=tk.LEFT, padx=(10, 0))
        
        # Help button
        help_btn = ttk.Button(status_frame, text="Help (F1)", width=10,
                            command=self._show_help)
        help_btn.pack(side=tk.RIGHT)

    # ------------------------------------------------------------------
    # Event handlers
    # ------------------------------------------------------------------
    def _parse_values(self, raw: str) -> List[int]:
        tokens = [token.strip() for token in raw.replace(";", ",").split(",") if token.strip()]
        values: List[int] = []
        for token in tokens:
            try:
                values.append(int(token))
            except ValueError:
                self.status_var.set(f"Ignoring invalid token '{token}'")
        return values

    def _on_tree_type_change(self) -> None:
        tree_label = self.tree_type.get()
        if tree_label == "BST":
            self.tree = BinarySearchTree()
            self.status_var.set("Switched to Binary Search Tree (no automatic balancing)")
        else:
            self.tree = AVLTree()
            self.status_var.set("Switched to AVL Tree (automatic balancing enabled)")
        
        # Clear all visual state
        self.animation = None
        self.selected_node = None
        self.highlighted_nodes.clear()
        self.node_colors.clear()
        self.recently_modified_nodes.clear()
        self.pulse_nodes.clear()
        
        self._update_animation_info()
        self._draw_frame(None)

    def _on_insert(self) -> None:
        if not self.value_entry:
            return
        values = self._parse_values(self.value_entry.get())
        if not values:
            self.status_var.set("Please provide valid integer values to insert")
            return
            
        aggregated: List[RotationStep] = []
        inserted_nodes = []
        
        for value in values:
            result = self.tree.insert(value)
            if result.success:
                inserted_nodes.append(value)
                self._add_pulse_effect(value)  # Add pulse effect for new nodes
            aggregated.extend(result.steps)
            
        if aggregated:
            self._mark_nodes_as_modified(inserted_nodes)
            self._display_steps(aggregated, status=f"Inserted {len(inserted_nodes)} nodes: {inserted_nodes}")
        else:
            self.status_var.set("No new nodes were inserted (values already exist)")

    def _on_delete(self) -> None:
        if not self.value_entry:
            return
        values = self._parse_values(self.value_entry.get())
        if not values:
            self.status_var.set("Please provide valid integer values to delete")
            return
            
        aggregated: List[RotationStep] = []
        deleted_nodes = []
        
        for value in values:
            result = self.tree.delete(value)
            if result.success:
                deleted_nodes.append(value)
            aggregated.extend(result.steps)
            
        if aggregated:
            self._mark_nodes_as_modified(deleted_nodes)
            self._display_steps(aggregated, status=f"Deleted {len(deleted_nodes)} nodes: {deleted_nodes}")
        else:
            self.status_var.set("No nodes were deleted (values not found)")
    
    def _on_clear_all(self) -> None:
        """Clear the entire tree."""
        tree_label = self.tree_type.get()
        if tree_label == "BST":
            self.tree = BinarySearchTree()
        else:
            self.tree = AVLTree()
        
        # Clear all visual state
        self.animation = None
        self.selected_node = None
        self.highlighted_nodes.clear()
        self.node_colors.clear()
        self.recently_modified_nodes.clear()
        self.pulse_nodes.clear()
        
        self._update_animation_info()
        self._draw_frame(None)
        self.status_var.set("Tree cleared successfully")

    def _on_rotation(self, rotation_type: str) -> None:
        if not self.rotation_entry:
            return
        try:
            pivot = int(self.rotation_entry.get().strip())
        except ValueError:
            self.status_var.set("Rotation pivot must be a valid integer")
            return
            
        result = self.tree.perform_rotation(pivot, rotation_type)
        if result.steps:
            self._display_steps(result.steps, status=f"Applied {rotation_type.replace('-', '-')} rotation at node {pivot}")
        else:
            self.status_var.set(f"Could not perform {rotation_type} rotation at node {pivot}")

    def _on_generate_random(self) -> None:
        count = 8
        if self.random_count_spin:
            try:
                count = int(self.random_count_spin.get())
            except ValueError:
                self.status_var.set("Random count must be a valid integer")
                return
                
        # Create new tree
        tree_label = self.tree_type.get()
        if tree_label == "BST":
            self.tree = BinarySearchTree()
        else:
            self.tree = AVLTree()
            
        # Generate unique random values
        values = random.sample(range(10, 200), k=count)
        aggregated: List[RotationStep] = []
        
        for value in values:
            result = self.tree.insert(value)
            aggregated.extend(result.steps)
            
        if aggregated:
            self._display_steps(aggregated, status=f"Generated random tree with {count} nodes: {sorted(values)}")
        
        # Clear visual state
        self.selected_node = None
        self.highlighted_nodes.clear()
        self.node_colors.clear()

    def _on_prev_step(self) -> None:
        if not self.animation:
            self.status_var.set("No animation sequence available")
            return
        frame = self.animation.step_backward()
        self._draw_frame(frame)
        self._update_animation_info()
        if frame:
            self.status_var.set(frame.description)

    def _on_next_step(self) -> None:
        if not self.animation:
            self.status_var.set("No animation sequence available")
            return
        frame = self.animation.step_forward()
        self._draw_frame(frame)
        self._update_animation_info()
        if frame:
            self.status_var.set(frame.description)

    def _on_reset_animation(self) -> None:
        if not self.animation:
            self.status_var.set("No animation sequence available")
            return
        self.is_playing.set(False)
        self.play_button.config(text="▶ Play")
        frame = self.animation.seek(0)
        self._draw_frame(frame)
        self._update_animation_info()
        if frame:
            self.status_var.set(f"Reset to first frame: {frame.description}")
    
    def _on_last_frame(self) -> None:
        if not self.animation or len(self.animation) == 0:
            self.status_var.set("No animation sequence available")
            return
        frame = self.animation.seek(len(self.animation) - 1)
        self._draw_frame(frame)
        self._update_animation_info()
        if frame:
            self.status_var.set(f"Jumped to last frame: {frame.description}")
    
    def _on_play_pause(self) -> None:
        """Toggle animation playback."""
        if not self.animation:
            self.status_var.set("No animation sequence available for playback")
            return
            
        if self.is_playing.get():
            # Pause
            self.is_playing.set(False)
            self.play_button.config(text="▶ Play")
            self.status_var.set("Animation paused")
        else:
            # Play
            self.is_playing.set(True)
            self.play_button.config(text="⏸ Pause")
            self.status_var.set("Animation playing...")
            self._start_animation_thread()
    
    def _start_animation_thread(self) -> None:
        """Start the animation playback thread."""
        if self.animation_thread and self.animation_thread.is_alive():
            return
            
        def animate():
            while self.is_playing.get() and self.animation:
                current_frame = self.animation.current()
                if not current_frame:
                    break
                    
                # Check if at end
                if self.animation._index >= len(self.animation) - 1:
                    self.is_playing.set(False)
                    self.root.after(0, lambda: self.play_button.config(text="▶ Play"))
                    self.root.after(0, lambda: self.status_var.set("Animation completed"))
                    break
                
                # Move to next frame
                next_frame = self.animation.step_forward()
                self.root.after(0, lambda f=next_frame: self._draw_frame(f))
                self.root.after(0, self._update_animation_info)
                if next_frame:
                    self.root.after(0, lambda d=next_frame.description: self.status_var.set(d))
                
                # Wait based on speed setting
                delay = 1.0 / max(self.animation_speed.get(), 0.1)
                time.sleep(delay)
        
        self.animation_thread = threading.Thread(target=animate, daemon=True)
        self.animation_thread.start()

    # ------------------------------------------------------------------
    # Mouse and interaction event handlers
    # ------------------------------------------------------------------
    def _on_canvas_click(self, event) -> None:
        """Handle mouse clicks on the canvas."""
        if not self.animation:
            return
            
        current_frame = self.animation.current()
        if not current_frame:
            return
            
        # Find clicked node
        clicked_node = self._find_node_at_position(event.x, event.y, current_frame.layout)
        
        if clicked_node is not None:
            # Toggle selection
            if self.selected_node == clicked_node:
                self.selected_node = None
                self.status_var.set("Node deselected")
            else:
                self.selected_node = clicked_node
                self.status_var.set(f"Selected node: {clicked_node}")
                
                # Update rotation entry if a node is selected
                if self.rotation_entry:
                    self.rotation_entry.delete(0, tk.END)
                    self.rotation_entry.insert(0, str(clicked_node))
            
            # Redraw to show selection
            self._draw_frame(current_frame)
        else:
            # Clicked empty area - clear selection
            if self.selected_node is not None:
                self.selected_node = None
                self.status_var.set("Selection cleared")
                self._draw_frame(current_frame)

    def _on_canvas_hover(self, event) -> None:
        """Handle mouse hover over the canvas."""
        if not self.animation:
            return
            
        current_frame = self.animation.current()
        if not current_frame:
            return
            
        # Find hovered node
        hovered_node = self._find_node_at_position(event.x, event.y, current_frame.layout)
        
        # Update cursor and highlighting
        if hovered_node is not None:
            if self.canvas:
                self.canvas.config(cursor="hand2")
            # Add hover highlighting
            if hovered_node not in self.highlighted_nodes:
                self.highlighted_nodes.add(hovered_node)
                self._draw_frame(current_frame)
        else:
            if self.canvas:
                self.canvas.config(cursor="arrow")
            # Remove hover highlighting
            if self.highlighted_nodes:
                self.highlighted_nodes.clear()
                self._draw_frame(current_frame)

    def _on_canvas_leave(self, event) -> None:
        """Handle mouse leaving the canvas."""
        if self.canvas:
            self.canvas.config(cursor="arrow")
        # Clear hover highlighting
        if self.highlighted_nodes:
            self.highlighted_nodes.clear()
            if self.animation:
                current_frame = self.animation.current()
                if current_frame:
                    self._draw_frame(current_frame)

    def _find_node_at_position(self, x: int, y: int, layout: Dict[int, LayoutPoint]) -> Optional[int]:
        """Find a node at the given canvas coordinates."""
        for node_key, point in layout.items():
            distance = math.sqrt((x - point.x) ** 2 + (y - point.y) ** 2)
            radius = SELECTED_NODE_RADIUS if node_key == self.selected_node else NODE_RADIUS
            if distance <= radius:
                return node_key
        return None

    def _on_canvas_right_click(self, event) -> None:
        """Handle right-click context menu on canvas."""
        if not self.animation:
            return
            
        current_frame = self.animation.current()
        if not current_frame:
            return
            
        # Find right-clicked node
        clicked_node = self._find_node_at_position(event.x, event.y, current_frame.layout)
        
        # Create context menu
        context_menu = tk.Menu(self.root, tearoff=0)
        
        if clicked_node is not None:
            # Node-specific menu
            context_menu.add_command(label=f"Select Node {clicked_node}", 
                                   command=lambda: self._select_node(clicked_node))
            context_menu.add_command(label=f"Delete Node {clicked_node}", 
                                   command=lambda: self._delete_node(clicked_node))
            context_menu.add_separator()
            context_menu.add_command(label=f"Rotate Left at {clicked_node}", 
                                   command=lambda: self._rotate_at_node(clicked_node, "left"))
            context_menu.add_command(label=f"Rotate Right at {clicked_node}", 
                                   command=lambda: self._rotate_at_node(clicked_node, "right"))
            context_menu.add_command(label=f"Left-Right Rotation at {clicked_node}", 
                                   command=lambda: self._rotate_at_node(clicked_node, "left-right"))
            context_menu.add_command(label=f"Right-Left Rotation at {clicked_node}", 
                                   command=lambda: self._rotate_at_node(clicked_node, "right-left"))
        else:
            # General menu
            context_menu.add_command(label="Generate Random Tree", command=self._on_generate_random)
            context_menu.add_command(label="Clear Tree", command=self._on_clear_all)
            context_menu.add_separator()
            context_menu.add_command(label="Reset Animation", command=self._on_reset_animation)
            
        if self.selected_node is not None:
            context_menu.add_separator()
            context_menu.add_command(label="Clear Selection", command=self._clear_selection)
        
        # Show context menu
        try:
            context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            context_menu.grab_release()

    def _select_node(self, node_key: int) -> None:
        """Select a specific node."""
        self.selected_node = node_key
        self.status_var.set(f"Selected node: {node_key}")
        if self.rotation_entry:
            self.rotation_entry.delete(0, tk.END)
            self.rotation_entry.insert(0, str(node_key))
        if self.animation:
            current_frame = self.animation.current()
            if current_frame:
                self._draw_frame(current_frame)

    def _delete_node(self, node_key: int) -> None:
        """Delete a specific node."""
        if self.value_entry:
            self.value_entry.delete(0, tk.END)
            self.value_entry.insert(0, str(node_key))
        self._on_delete()

    def _rotate_at_node(self, node_key: int, rotation_type: str) -> None:
        """Perform rotation at a specific node."""
        if self.rotation_entry:
            self.rotation_entry.delete(0, tk.END)
            self.rotation_entry.insert(0, str(node_key))
        self._on_rotation(rotation_type)

    def _show_help(self) -> None:
        """Show help dialog with keyboard shortcuts and usage instructions."""
        help_window = tk.Toplevel(self.root)
        help_window.title("Advanced Tree Visualization Tool - Help")
        help_window.geometry("600x500")
        help_window.configure(bg=BACKGROUND_COLOR)
        help_window.transient(self.root)
        help_window.grab_set()
        
        # Center the window
        help_window.geometry("+{}+{}".format(
            self.root.winfo_rootx() + 50,
            self.root.winfo_rooty() + 50
        ))
        
        # Create scrollable text area
        main_frame = ttk.Frame(help_window, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = ttk.Label(main_frame, text="Help & Keyboard Shortcuts", 
                               font=("Segoe UI", 16, "bold"))
        title_label.pack(pady=(0, 20))
        
        # Create text widget with scrollbar
        text_frame = ttk.Frame(main_frame)
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        text_widget = tk.Text(text_frame, wrap=tk.WORD, font=("Segoe UI", 10),
                             bg="white", relief="solid", borderwidth=1)
        scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Help content
        help_content = """KEYBOARD SHORTCUTS:

• Ctrl+N       Generate new random tree
• Ctrl+C       Clear entire tree  
• Delete       Delete selected node
• Space        Play/Pause animation
• Left Arrow   Previous animation step
• Right Arrow  Next animation step
• Home         Reset to first animation frame
• End          Jump to last animation frame
• Ctrl+S       Toggle smooth animations
• Escape       Clear node selection
• F1           Show this help dialog

MOUSE INTERACTIONS:

• Left Click   Select/deselect nodes
• Right Click  Open context menu with options
• Hover        Highlight nodes and connections
• Drag         (Feature coming soon)

TREE OPERATIONS:

Insert Nodes:
- Enter comma-separated values in the input field
- Click "Insert Nodes" or press Enter
- New nodes will pulse and be highlighted

Delete Nodes:
- Enter comma-separated values to delete
- Or select a node and press Delete key
- Or right-click a node and choose delete

Manual Rotations:
- Select a node as pivot point
- Choose rotation type (Left, Right, Left-Right, Right-Left)
- Or right-click a node for rotation options

TREE TYPES:

Binary Search Tree (BST):
- Basic binary search tree without balancing
- Manual rotations available for learning

AVL Tree:
- Self-balancing binary search tree
- Automatic rebalancing after insertions/deletions
- Height difference between subtrees ≤ 1

ANIMATION CONTROLS:

• Use playback controls to step through operations
• Adjust animation speed with the slider
• Enable/disable smooth animations
• Progress indicator shows current step

VISUAL FEEDBACK:

• Blue: Regular nodes
• Purple: Selected nodes  
• Green: Hovered nodes
• Orange: New/modified nodes
• Red: Recently modified nodes
• Pulsing: Nodes with special effects

TIPS:

• Click nodes to select them for operations
• Use keyboard shortcuts for faster navigation
• Right-click for context-sensitive menus
• Hover over controls for helpful tooltips
• F1 brings up this help anytime"""

        text_widget.insert(tk.END, help_content)
        text_widget.config(state=tk.DISABLED)  # Make it read-only
        
        # Close button
        close_btn = ttk.Button(main_frame, text="Close", 
                              command=help_window.destroy, style='Primary.TButton')
        close_btn.pack(pady=(20, 0))

    # ------------------------------------------------------------------
    # Helper methods
    # ------------------------------------------------------------------
    def _update_animation_info(self) -> None:
        """Update the animation progress information."""
        if not self.animation or len(self.animation) == 0:
            self.current_step_var.set("0")
            self.total_steps_var.set("0")
        else:
            self.current_step_var.set(str(self.animation._index + 1))
            self.total_steps_var.set(str(len(self.animation)))

    def _display_steps(self, steps: List[RotationStep], status: Optional[str] = None) -> None:
        if not steps:
            self.status_var.set(status or "Operation produced no animation steps")
            self._update_animation_info()
            return
        
        # Use smooth animations if enabled and there are multiple steps
        if self.use_smooth_animations.get() and len(steps) > 1:
            self.animation = SmoothAnimationSequence(steps, self.layout_engine)
        else:
            self.animation = AnimationSequence(steps, self.layout_engine)
            
        frame = self.animation.seek(0)
        self._draw_frame(frame)
        self._update_animation_info()
        
        if frame:
            if status and frame.description:
                self.status_var.set(f"{status} — {frame.description}")
            else:
                self.status_var.set(status or frame.description)
        else:
            self.status_var.set(status or "No frame to display")

    def _get_node_color(self, key: int) -> str:
        """Get the color for a specific node based on its state."""
        # Priority order for node colors
        if key in self.node_colors:
            return self.node_colors[key]
        elif key == self.selected_node:
            return SELECTED_NODE_COLOR
        elif key in self.highlighted_nodes:
            return HOVER_NODE_COLOR
        elif key in self.recently_modified_nodes:
            return MODIFIED_NODE_COLOR
        elif key in self.pulse_nodes:
            return NEW_NODE_COLOR
        else:
            return NODE_COLOR

    def _get_edge_color(self, parent_key: int, child_key: int) -> Tuple[str, int]:
        """Get edge color and width based on node states."""
        # Determine edge color and thickness
        if (parent_key == self.selected_node or child_key == self.selected_node or
            parent_key in self.highlighted_nodes or child_key in self.highlighted_nodes):
            return SELECTED_EDGE_COLOR, 4
        elif (parent_key in self.recently_modified_nodes or child_key in self.recently_modified_nodes):
            return HIGHLIGHTED_EDGE_COLOR, 3
        else:
            return EDGE_COLOR, 2

    def _mark_nodes_as_modified(self, node_keys: List[int]) -> None:
        """Mark nodes as recently modified for visual feedback."""
        self.recently_modified_nodes.update(node_keys)
        # Clear after some time
        def clear_modified():
            for key in node_keys:
                self.recently_modified_nodes.discard(key)
        self.root.after(2000, clear_modified)

    def _add_pulse_effect(self, node_key: int) -> None:
        """Add pulsing effect to a node."""
        self.pulse_nodes.add(node_key)
        # Remove pulse effect after animation
        self.root.after(1500, lambda: self.pulse_nodes.discard(node_key))

    def _draw_frame(self, frame: Optional[AnimationFrame]) -> None:
        if not self.canvas:
            return
            
        self.canvas.delete("all")
        
        if not frame:
            # Draw empty state message
            center_x = CANVAS_WIDTH // 2
            center_y = CANVAS_HEIGHT // 2
            self.canvas.create_text(center_x, center_y, 
                                  text="Tree is empty\nAdd nodes to get started", 
                                  fill=NEUTRAL_COLOR, font=("Segoe UI", 14), justify=tk.CENTER)
            return

        # Draw edges first with enhanced styling
        for point in frame.layout.values():
            if point.parent is None:
                continue
            parent_point = frame.layout.get(point.parent)
            if not parent_point:
                continue
                
            # Get enhanced edge styling
            edge_color, edge_width = self._get_edge_color(point.parent, point.key)
            
            # Draw edge shadow
            shadow_offset = 2
            self.canvas.create_line(parent_point.x + shadow_offset, parent_point.y + shadow_offset, 
                                  point.x + shadow_offset, point.y + shadow_offset, 
                                  fill=NODE_SHADOW_COLOR, width=edge_width, tags="shadow")
            
            # Draw main edge
            self.canvas.create_line(parent_point.x, parent_point.y, 
                                  point.x, point.y, 
                                  fill=edge_color, width=edge_width, tags="edge")

        # Draw nodes with enhanced styling and effects
        for point in frame.layout.values():
            x = point.x
            y = point.y
            
            # Determine node radius with pulse effect
            base_radius = SELECTED_NODE_RADIUS if point.key == self.selected_node else NODE_RADIUS
            if point.key in self.pulse_nodes:
                # Pulsing effect
                pulse_factor = 1.0 + 0.2 * math.sin(time.time() * 10)  # Fast pulse
                radius = int(base_radius * pulse_factor)
            else:
                radius = base_radius
            
            # Node shadow with dynamic offset
            shadow_offset = 4 if point.key == self.selected_node else 3
            self.canvas.create_oval(x - radius + shadow_offset, y - radius + shadow_offset,
                                  x + radius + shadow_offset, y + radius + shadow_offset,
                                  fill=NODE_SHADOW_COLOR, outline="", tags="shadow")
            
            # Node background with enhanced colors
            node_color = self._get_node_color(point.key)
            border_color = NODE_BORDER_COLOR
            border_width = 3 if point.key == self.selected_node else 2
            
            self.canvas.create_oval(x - radius, y - radius, x + radius, y + radius,
                                  fill=node_color, outline=border_color, width=border_width, tags="node")
            
            # Inner highlight for 3D effect
            if radius > 15:  # Only for larger nodes
                highlight_radius = radius - 5
                highlight_color = self._lighten_color(node_color, 0.4)
                self.canvas.create_oval(x - highlight_radius + 2, y - highlight_radius + 2,
                                      x + highlight_radius - 2, y + highlight_radius - 2,
                                      fill="", outline=highlight_color, width=1, tags="highlight")
            
            # Node text with shadow effect
            # Text shadow
            self.canvas.create_text(x + 1, y + 1, text=str(point.key), 
                                  fill="black", font=NODE_FONT, tags="text-shadow")
            # Main text
            self.canvas.create_text(x, y, text=str(point.key), 
                                  fill=NODE_TEXT_COLOR, font=NODE_FONT, tags="text")
            
            # Special effects for selected nodes
            if point.key == self.selected_node:
                # Selection ring with glow effect
                for i, offset in enumerate([8, 6, 4]):
                    ring_radius = radius + offset
                    alpha_color = SELECTED_NODE_COLOR if i == 0 else self._lighten_color(SELECTED_NODE_COLOR, 0.3 + i * 0.2)
                    self.canvas.create_oval(x - ring_radius, y - ring_radius,
                                          x + ring_radius, y + ring_radius,
                                          fill="", outline=alpha_color, width=1, tags="selection")
            
            # Hover glow effect
            if point.key in self.highlighted_nodes and point.key != self.selected_node:
                glow_radius = radius + 5
                self.canvas.create_oval(x - glow_radius, y - glow_radius,
                                      x + glow_radius, y + glow_radius,
                                      fill="", outline=HOVER_NODE_COLOR, width=2, tags="hover")

        # Schedule next frame for pulsing nodes
        if self.pulse_nodes:
            self.root.after(50, lambda: self._draw_frame(frame) if frame else None)

        self.canvas.update_idletasks()

    def _lighten_color(self, color: str, factor: float) -> str:
        """Lighten a hex color by the given factor."""
        try:
            # Convert hex to RGB
            color = color.lstrip('#')
            rgb = tuple(int(color[i:i+2], 16) for i in (0, 2, 4))
            
            # Lighten each component
            lightened = tuple(min(255, int(c + (255 - c) * factor)) for c in rgb)
            
            # Convert back to hex
            return f"#{lightened[0]:02x}{lightened[1]:02x}{lightened[2]:02x}"
        except:
            return "#ffffff"  # Default to white if conversion fails

    def _setup_tooltips(self) -> None:
        """Setup tooltips for enhanced user experience."""
        if hasattr(self, 'value_entry') and self.value_entry:
            ToolTip(self.value_entry, "Enter comma-separated integers\nExample: 50, 30, 70, 20, 80")
        
        if hasattr(self, 'rotation_entry') and self.rotation_entry:
            ToolTip(self.rotation_entry, "Enter the key of the node to rotate around")
        
        if hasattr(self, 'random_count_spin') and self.random_count_spin:
            ToolTip(self.random_count_spin, "Number of random nodes to generate (3-20)")
        
        if hasattr(self, 'canvas') and self.canvas:
            ToolTip(self.canvas, "Click on nodes to select them\nHover to highlight connections")

    def _setup_keyboard_shortcuts(self) -> None:
        """Setup keyboard shortcuts for enhanced productivity."""
        # Bind keyboard shortcuts to the main window
        self.root.bind('<Control-n>', lambda e: self._on_generate_random())  # Ctrl+N: New random tree
        self.root.bind('<Control-c>', lambda e: self._on_clear_all())  # Ctrl+C: Clear tree
        self.root.bind('<Delete>', lambda e: self._delete_selected_node())  # Delete: Remove selected node
        self.root.bind('<space>', lambda e: self._on_play_pause())  # Space: Play/Pause animation
        self.root.bind('<Left>', lambda e: self._on_prev_step())  # Left Arrow: Previous step
        self.root.bind('<Right>', lambda e: self._on_next_step())  # Right Arrow: Next step
        self.root.bind('<Home>', lambda e: self._on_reset_animation())  # Home: Reset animation
        self.root.bind('<End>', lambda e: self._on_last_frame())  # End: Last frame
        self.root.bind('<Control-s>', lambda e: self._toggle_smooth_animations())  # Ctrl+S: Toggle smooth
        self.root.bind('<Escape>', lambda e: self._clear_selection())  # Escape: Clear selection
        self.root.bind('<F1>', lambda e: self._show_help())  # F1: Show help
        
        # Make sure the window can receive focus
        self.root.focus_set()

    def _delete_selected_node(self) -> None:
        """Delete the currently selected node."""
        if self.selected_node is not None:
            if self.value_entry:
                self.value_entry.delete(0, tk.END)
                self.value_entry.insert(0, str(self.selected_node))
            self._on_delete()

    def _toggle_smooth_animations(self) -> None:
        """Toggle smooth animations on/off."""
        current = self.use_smooth_animations.get()
        self.use_smooth_animations.set(not current)
        status = "enabled" if not current else "disabled"
        self.status_var.set(f"Smooth animations {status}")

    def _clear_selection(self) -> None:
        """Clear the current selection."""
        if self.selected_node is not None:
            self.selected_node = None
            self.status_var.set("Selection cleared")
            if self.animation:
                current_frame = self.animation.current()
                if current_frame:
                    self._draw_frame(current_frame)

    def run(self) -> None:
        self.root.mainloop()


# ------------------------------------------------------------------
# Tooltip system for enhanced UI
# ------------------------------------------------------------------
class ToolTip:
    """Enhanced tooltip system for better user experience."""
    
    def __init__(self, widget, text=''):
        self.widget = widget
        self.text = text
        self.tipwindow = None
        self.widget.bind('<Enter>', self._on_enter)
        self.widget.bind('<Leave>', self._on_leave)
        self.widget.bind('<Motion>', self._on_motion)
    
    def _on_enter(self, event=None):
        self._show_tip()
    
    def _on_leave(self, event=None):
        self._hide_tip()
    
    def _on_motion(self, event=None):
        if self.tipwindow:
            self._update_position(event)
    
    def _show_tip(self):
        if self.tipwindow or not self.text:
            return
        # Try to get bbox for widgets that support it, else fallback
        bbox = None
        if hasattr(self.widget, 'bbox'):
            try:
                bbox = self.widget.bbox("insert")
            except Exception:
                bbox = None
        if bbox is None:
            x, y, cx, cy = 0, 0, 0, 0
        else:
            x, y, cx, cy = bbox
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 20

        self.tipwindow = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        tw.configure(bg='black')

        label = tk.Label(tw, text=self.text, justify=tk.LEFT,
                        background='#ffffe0', foreground='black',
                        relief=tk.SOLID, borderwidth=1,
                        font=("Segoe UI", 9), padx=8, pady=4)
        label.pack(ipadx=1)
    
    def _update_position(self, event):
        if self.tipwindow:
            x = self.widget.winfo_rootx() + event.x + 25
            y = self.widget.winfo_rooty() + event.y + 20
            self.tipwindow.wm_geometry(f"+{x}+{y}")
    
    def _hide_tip(self):
        if self.tipwindow:
            self.tipwindow.destroy()
            self.tipwindow = None

    def set_text(self, new_text):
        self.text = new_text


def main() -> None:
    app = TreeApp()
    app.run()


if __name__ == "__main__":
    main()
