import customtkinter as ctk
import tkinter as tk
import json
from tkinter import filedialog
from src.concurrency.worker_thread import AlgorithmWorker
from src.algorithms.search.informed import (
    AStarSearch, 
    DijkstraSearch, 
    GreedyBestFirstSearch,
    BreadthFirstSearch,
    DepthFirstSearch
)

class SearchView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        
        # Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Left Panel: Settings
        self.settings_frame = ctk.CTkFrame(self, width=250)
        self.settings_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.settings_frame.grid_propagate(False)

        ctk.CTkLabel(self.settings_frame, text="SEARCH CONFIG", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=10)

        self.tutorial_btn = ctk.CTkButton(self.settings_frame, text="💡 HOW TO USE", command=self.show_tutorial,
                                          fg_color=self.master.master.master.app_settings.get("accent_color", "#1f6aa5"))
        self.tutorial_btn.pack(pady=(0, 10), padx=20, fill="x")
        
        ctk.CTkLabel(self.settings_frame, text="Grid Size:").pack(pady=(5, 0))
        self.size_var = ctk.StringVar(value="20x20")
        self.size_menu = ctk.CTkOptionMenu(self.settings_frame, values=["10x10", "20x20", "30x30", "40x40"], variable=self.size_var, command=self.reset_grid)
        self.size_menu.pack(pady=5, padx=20, fill="x")
        
        ctk.CTkLabel(self.settings_frame, text="Algorithm:").pack(pady=(5, 0))
        self.algo_var = ctk.StringVar(value="A* Search")
        self.algo_menu = ctk.CTkOptionMenu(self.settings_frame, values=["A* Search", "Dijkstra", "Greedy BFS", "BFS (Uninformed)", "DFS (Uninformed)"], variable=self.algo_var)
        self.algo_menu.pack(pady=5, padx=20, fill="x")

        self.diagonal_switch = ctk.CTkSwitch(self.settings_frame, text="Allow Diagonals")
        self.diagonal_switch.pack(pady=10, padx=20)

        ctk.CTkLabel(self.settings_frame, text="Draw Mode:").pack(pady=(5, 0))
        self.draw_mode = ctk.StringVar(value="Wall")
        self.mode_menu = ctk.CTkOptionMenu(self.settings_frame, values=["Start", "End", "Wall", "Eraser"], variable=self.draw_mode)
        self.mode_menu.pack(pady=5, padx=20, fill="x")

        ctk.CTkLabel(self.settings_frame, text="Visualization Speed:").pack(pady=(5, 0))
        self.speed_slider = ctk.CTkSlider(self.settings_frame, from_=0, to=0.5, number_of_steps=50)
        self.speed_slider.pack(pady=5, padx=20)

        self.clear_btn = ctk.CTkButton(self.settings_frame, text="🗑 CLEAR GRID", command=self.reset_grid,
                                       fg_color="transparent", border_width=1)
        self.clear_btn.pack(pady=(10, 5), padx=20, fill="x")

        self.maze_btn = ctk.CTkButton(self.settings_frame, text="🧩 RANDOM MAZE", command=self.generate_maze,
                                      fg_color="transparent", border_width=1)
        self.maze_btn.pack(pady=5, padx=20, fill="x")

        # Persistence Buttons
        self.persistence_frame = ctk.CTkFrame(self.settings_frame, fg_color="transparent")
        self.persistence_frame.pack(fill="x", pady=5)
        
        self.import_btn = ctk.CTkButton(self.persistence_frame, text="📂 IMPORT", width=95, command=self.import_maze,
                                        fg_color="transparent", border_width=1)
        self.import_btn.pack(side="left", padx=(20, 5))
        
        self.export_btn = ctk.CTkButton(self.persistence_frame, text="💾 EXPORT", width=95, command=self.export_maze,
                                        fg_color="transparent", border_width=1)
        self.export_btn.pack(side="right", padx=(5, 20))

        self.start_btn = ctk.CTkButton(self.settings_frame, text="▶ RUN SEARCH", command=self.run_search)
        self.start_btn.pack(pady=(15, 10), padx=20, fill="x")

        # Right Panel: Canvas
        self.canvas_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.canvas_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        
        app = self.winfo_toplevel()
        mode = app.app_settings.get("appearance_mode", "Dark") if hasattr(app, "app_settings") else "Dark"
        bg_color = "#09090b" if mode == "Cyberpunk" else "#2b2b2b"
        self.canvas = tk.Canvas(self.canvas_frame, bg=bg_color, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        
        self.canvas.bind("<B1-Motion>", self.on_paint)
        self.canvas.bind("<Button-1>", self.on_paint)
        self.canvas.bind("<Configure>", self.on_resize)

        # State
        self.rows = 20
        self.cols = 20
        self.grid_data = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
        self.start_node = (0, 0)
        self.end_node = (self.rows-1, self.cols-1)
        self.rects = []
        self.cell_w = 0
        self.cell_h = 0
        self.worker = None

        # Wait a small moment to let canvas get its dimensions
        self.after(100, self.reset_grid)

    def on_resize(self, event=None):
        self.draw_grid()

    def reset_grid(self, _=None):
        if self.worker and self.worker.is_alive(): 
            self.worker.stop()
            self.master.master.master.log("⚠️ Search stopped to reset grid.")
            
        size = int(self.size_var.get().split('x')[0])
        self.rows = size
        self.cols = size
        self.grid_data = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
        self.start_node = (0, 0)
        self.end_node = (self.rows-1, self.cols-1)

        # Initial creation of rectangles
        self.canvas.delete("all")
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w <= 1: w = 800 # Fallback
        if h <= 1: h = 600 # Fallback
        
        self.cell_w = w / self.cols
        self.cell_h = h / self.rows
        
        app = self.master.master.master
        mode = app.app_settings.get("appearance_mode", "Dark")
        bg_color = "#09090b" if mode == "Cyberpunk" else "#2b2b2b"
        outline_color = "#1a0b1c" if mode == "Cyberpunk" else "#3b3b3b"

        self.rects = [[None for _ in range(self.cols)] for _ in range(self.rows)]
        for r in range(self.rows):
            for c in range(self.cols):
                x1, y1 = c * self.cell_w, r * self.cell_h
                x2, y2 = x1 + self.cell_w, y1 + self.cell_h
                self.rects[r][c] = self.canvas.create_rectangle(x1, y1, x2, y2, fill=bg_color, outline=outline_color)
        
        self.draw_grid()
        self.master.master.master.log(f"Grid reset to {size}x{size}")

    def generate_maze(self):
        """Generates a simple random maze."""
        self.reset_grid()
        import random
        for r in range(self.rows):
            for c in range(self.cols):
                if (r, c) != self.start_node and (r, c) != self.end_node:
                    if random.random() < 0.25: # 25% chance of wall
                        self.grid_data[r][c] = 1
        self.draw_grid()
        self.master.master.master.log("Generated random maze.")

    def on_paint(self, event):
        if self.cell_w == 0 or self.cell_h == 0: return
        c = int(event.x / self.cell_w)
        r = int(event.y / self.cell_h)

        if 0 <= r < self.rows and 0 <= c < self.cols:
            mode = self.draw_mode.get()
            if mode == "Wall" and (r, c) != self.start_node and (r, c) != self.end_node:
                self.grid_data[r][c] = 1
            elif mode == "Eraser" and (r, c) != self.start_node and (r, c) != self.end_node:
                self.grid_data[r][c] = 0
            elif mode == "Start" and self.grid_data[r][c] != 1 and (r, c) != self.end_node:
                self.start_node = (r, c)
            elif mode == "End" and self.grid_data[r][c] != 1 and (r, c) != self.start_node:
                self.end_node = (r, c)
            self.draw_grid()

    def draw_grid(self, explored=None, path=None):
        if not self.rects: return

        app = self.master.master.master
        mode = app.app_settings.get("appearance_mode", "Dark")
        is_cyber = mode == "Cyberpunk"

        for r in range(self.rows):
            for c in range(self.cols):
                color = "#09090b" if is_cyber else "#2b2b2b"
                if self.grid_data[r][c] == 1:
                    color = "#1a0b1c" if is_cyber else "#7f8c8d" # Wall
                elif (r, c) == self.start_node:
                    color = "#fcee0a" if is_cyber else "#e74c3c" # Start
                elif (r, c) == self.end_node:
                    color = "#ff003c" if is_cyber else "#2ecc71" # End
                elif path and (r, c) in path:
                    color = "#00ff41" if is_cyber else "#f1c40f" # Path
                elif explored and (r, c) in explored:
                    color = "#00f0ff" if is_cyber else "#3498db" # Explored

                self.canvas.itemconfig(self.rects[r][c], fill=color)

    def run_search(self):
        if self.worker and self.worker.is_alive(): 
            self.master.master.master.log("⚠️ A search is already running! Please clear grid or wait.")
            return

        algo_name = self.algo_var.get()
        is_diag = self.diagonal_switch.get()
        self.master.master.master.log(f"🚀 RUNNING: {algo_name.upper()} ({'8-way' if is_diag else '4-way'})")

        params = (self.grid_data, self.start_node, self.end_node, is_diag)
        
        if algo_name == "A* Search":
            algo = AStarSearch(*params)
        elif algo_name == "Dijkstra":
            algo = DijkstraSearch(*params)
        elif algo_name == "Greedy BFS":
            algo = GreedyBestFirstSearch(*params)
        elif algo_name == "BFS (Uninformed)":
            algo = BreadthFirstSearch(*params)
        elif algo_name == "DFS (Uninformed)":
            algo = DepthFirstSearch(*params)

        self.worker = AlgorithmWorker(
            algo.run,
            on_progress=lambda *args: self.after(0, self.update_viz, *args),
            on_complete=lambda res: self.after(0, self.finish_search, res),
            get_delay=lambda: self.speed_slider.get()
        )
        self.worker.start()

    def export_maze(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON Files", "*.json")])
        if not file_path: return
        
        data = {
            "rows": self.rows,
            "cols": self.cols,
            "start": self.start_node,
            "end": self.end_node,
            "grid": self.grid_data
        }
        try:
            with open(file_path, 'w') as f:
                json.dump(data, f)
            self.master.master.master.log(f"💾 Maze exported to {file_path}")
        except Exception as e:
            self.master.master.master.log(f"❌ Export failed: {e}")

    def import_maze(self):
        file_path = filedialog.askopenfilename(filetypes=[("JSON Files", "*.json")])
        if not file_path: return
        
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            
            # Map back from list to tuple if necessary (JSON saves tuples as lists)
            self.rows = data["rows"]
            self.cols = data["cols"]
            self.start_node = tuple(data["start"])
            self.end_node = tuple(data["end"])
            self.grid_data = data["grid"]
            
            self.size_var.set(f"{self.rows}x{self.cols}")
            self.canvas.delete("all")
            self.after(50, self.draw_grid_full_reset) # Delay to allow resize
            self.master.master.master.log(f"📂 Maze imported from {file_path}")
        except Exception as e:
            self.master.master.master.log(f"❌ Import failed: {e}")

    def draw_grid_full_reset(self):
        # Force a complete redraw from scratch (important for imports with different sizes)
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        self.cell_w = w / self.cols
        self.cell_h = h / self.rows
        
        app = self.master.master.master
        mode = app.app_settings.get("appearance_mode", "Dark")
        bg_color = "#09090b" if mode == "Cyberpunk" else "#2b2b2b"
        outline_color = "#1a0b1c" if mode == "Cyberpunk" else "#3b3b3b"

        self.rects = [[None for _ in range(self.cols)] for _ in range(self.rows)]
        for r in range(self.rows):
            for c in range(self.cols):
                x1, y1 = c * self.cell_w, r * self.cell_h
                x2, y2 = x1 + self.cell_w, y1 + self.cell_h
                self.rects[r][c] = self.canvas.create_rectangle(x1, y1, x2, y2, fill=bg_color, outline=outline_color)
        self.draw_grid()

    def update_viz(self, explored, path):
        app = self.master.master.master
        if not app.app_settings.get("performance_mode", False):
            self.draw_grid(explored=explored, path=path)
        app.log(f"🔍 SEARCHING: Explored {len(explored)} nodes...", is_verbose=True)

    def finish_search(self, results):
        app = self.master.master.master
        if results:
            path, explored, exec_time = results
            self.draw_grid(explored=explored, path=path)
            if path:
                app.log(f"✅ FINISHED: Path found in {exec_time:.3f}s (Len: {len(path)})")
            else:
                app.log(f"⚠️ NO PATH FOUND in {exec_time:.3f}s")
            app.play_completion_sound()
        else:
            app.log("⚠️ Algorithm failed")

    def show_tutorial(self):
        from src.components.tutorial import TutorialWindow
        steps = [
            {"icon": "📏", "title": "Grid Setup", "text": "First, select your desired grid size or click 'RANDOM MAZE' to generate an instant obstacle course. Use 'IMPORT' to load saved mazes."},
            {"icon": "🖌", "title": "Interactive Painting", "text": "Use the 'Draw Mode' dropdown to place custom Start, End, or Wall nodes directly on the grid using your mouse."},
            {"icon": "📐", "title": "Advanced Logic", "text": "Toggle 'Allow Diagonals' to switch between Manhattan (4-way) and Chebyshev (8-way) pathfinding movement."},
            {"icon": "🧠", "title": "Algorithms", "text": "Select from A*, Dijkstra, Greedy BFS, or standard BFS/DFS for a comprehensive search comparison."},
            {"icon": "▶️", "title": "Execute & Save", "text": "Adjust the visualization speed, hit 'RUN SEARCH', and use 'EXPORT' to save your best maze designs for later!"}
        ]
        TutorialWindow(self, steps=steps, title="Search Tutorial")
