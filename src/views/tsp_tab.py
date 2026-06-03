import customtkinter as ctk
import numpy as np
import random
from src.components.graph_canvas import GraphCanvas
from src.components.control_bar import ControlBar
from src.algorithms.tsp.genetic import GeneticAlgorithm
from src.algorithms.tsp.simulated_annealing import SimulatedAnnealing
from src.concurrency.worker_thread import AlgorithmWorker
from src.utils.config import (
    ACCENT_COLOR,
    DEFAULT_TSP_SIZE,
    DEFAULT_GA_POPULATION,
    DEFAULT_GA_GENERATIONS,
    DEFAULT_GA_MUTATION_RATE,
    DEFAULT_SA_TEMP,
    DEFAULT_SA_ITERATIONS,
    DEFAULT_SA_COOLING
)

from src.algorithms.tsp.aco import AntColonyOptimization
from src.algorithms.tsp.nearest_neighbor import NearestNeighbor
import json
from tkinter import filedialog
import threading

class TSPView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        
        # Layout: Left (Settings), Right (Visualization)
        self.grid_columnconfigure(1, weight=3)
        self.grid_rowconfigure(0, weight=1)
        
        # Left Panel: Settings
        self.settings_frame = ctk.CTkScrollableFrame(self, width=280)
        self.settings_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        self.setup_settings()
        
        # Right Panel: Visualization
        self.viz_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.viz_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        
        # Tabs for Visualization
        self.viz_tabs = ctk.CTkTabview(self.viz_frame, segmented_button_selected_color=ACCENT_COLOR)
        self.viz_tabs.pack(fill="both", expand=True)
        self.viz_tabs.add("Route View")
        self.viz_tabs.add("Convergence")
        self.viz_tabs.add("Performance")
        self.viz_tabs.add("Complexity")
        self.viz_tabs.add("Benchmarking")
        
        self.canvas_route = GraphCanvas(self.viz_tabs.tab("Route View"))
        self.canvas_route.pack(fill="both", expand=True)
        
        self.canvas_conv = GraphCanvas(self.viz_tabs.tab("Convergence"))
        self.canvas_conv.pack(fill="both", expand=True)

        self.canvas_perf = GraphCanvas(self.viz_tabs.tab("Performance"))
        self.canvas_perf.pack(fill="both", expand=True)

        self.canvas_complexity = GraphCanvas(self.viz_tabs.tab("Complexity"))
        self.canvas_complexity.pack(fill="both", expand=True)
        
        self.canvas_bench = GraphCanvas(self.viz_tabs.tab("Benchmarking"))
        self.canvas_bench.pack(fill="both", expand=True)
        
        self.control_bar = ControlBar(self.viz_frame, self.run_algorithm, self.stop_algorithm, self.reset_problem)
        self.control_bar.pack(fill="x", side="bottom", padx=10, pady=10)
        
        # State
        self.cities = []
        self.dist_matrix = None
        self.worker = None
        self.benchmark_results = {}
        # Wait for user to generate or load cities

    def setup_settings(self):
        app = self.master.master.master
        current_accent = app.app_settings.get("accent_color", ACCENT_COLOR)
        hover_color = app._get_hover_color(current_accent)

        ctk.CTkLabel(self.settings_frame, text="TSP CONFIGURATION", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=10)
        
        # Common Settings
        ctk.CTkLabel(self.settings_frame, text="Cities Count:").pack(pady=(10, 0))
        self.num_cities_slider = ctk.CTkSlider(self.settings_frame, from_=5, to=100, number_of_steps=95)
        self.num_cities_slider.pack(pady=5, padx=20)
        self.num_cities_slider.set(DEFAULT_TSP_SIZE)
        
        self.generate_cities_btn = ctk.CTkButton(self.settings_frame, text="🎲 GENERATE CITIES", 
                                                fg_color=current_accent, hover_color=hover_color,
                                                command=self.reset_problem)
        self.generate_cities_btn.pack(pady=(0, 10), padx=20)
        
        # Algorithm Selection
        ctk.CTkLabel(self.settings_frame, text="Active Algorithm:").pack(pady=(10, 0))
        self.algo_var = ctk.StringVar(value="Genetic Algorithm")
        self.algo_menu = ctk.CTkOptionMenu(self.settings_frame, values=["Genetic Algorithm", "Simulated Annealing", "Ant Colony Opt.", "Nearest Neighbor"], variable=self.algo_var)
        self.algo_menu.pack(pady=5, padx=20, fill="x")

        ctk.CTkLabel(self.settings_frame, text="Visualization Speed:").pack(pady=(10, 0))
        self.speed_slider = ctk.CTkSlider(self.settings_frame, from_=0, to=0.5, number_of_steps=50)
        self.speed_slider.pack(pady=5, padx=20)
        self.speed_slider.set(0.01)
        
        # Dynamic Parameters
        self.param_container = ctk.CTkFrame(self.settings_frame, fg_color="transparent")
        self.param_container.pack(fill="x", pady=10)
        
        self.setup_ga_params()
        self.setup_sa_params()
        self.setup_aco_params()

        # Tools
        ctk.CTkLabel(self.settings_frame, text="ADVANCED TOOLS", font=ctk.CTkFont(size=12, weight="bold")).pack(pady=(20, 10))
        
        self.tutorial_btn = ctk.CTkButton(self.settings_frame, text="💡 HOW TO USE", command=self.show_tutorial, 
                                         fg_color=current_accent, hover_color=hover_color)
        self.tutorial_btn.pack(pady=5, padx=20, fill="x")
        
        self.benchmark_btn = ctk.CTkButton(self.settings_frame, text="🚀 BENCHMARK ALL", command=self.run_benchmark, 
                                          fg_color="transparent", border_width=1, border_color=current_accent)
        self.benchmark_btn.pack(pady=5, padx=20, fill="x")

        self.complex_bench_btn = ctk.CTkButton(self.settings_frame, text="📊 COMPLEX ANALYSIS", command=self.run_complex_benchmark, 
                                              fg_color="transparent", border_width=1, border_color=current_accent)
        self.complex_bench_btn.pack(pady=5, padx=20, fill="x")
        
        self.import_btn = ctk.CTkButton(self.settings_frame, text="📂 IMPORT CITIES", command=self.import_cities,
                                       fg_color="transparent", border_width=1, border_color=current_accent)
        self.import_btn.pack(pady=5, padx=20, fill="x")

        self.export_btn = ctk.CTkButton(self.settings_frame, text="💾 EXPORT MATRIX", command=self.save_matrix,
                                       fg_color="transparent", border_width=1, border_color=current_accent)
        self.export_btn.pack(pady=5, padx=20, fill="x")

    def setup_ga_params(self):
        self.ga_frame = ctk.CTkFrame(self.param_container)
        self.ga_frame.pack(pady=5, fill="x", padx=10)
        self.ga_frame.grid_columnconfigure((0, 1), weight=1)
        
        ctk.CTkLabel(self.ga_frame, text="GA: Population & Generations", font=ctk.CTkFont(size=12)).grid(row=0, column=0, columnspan=2, pady=(5, 0))
        self.ga_pop_entry = ctk.CTkEntry(self.ga_frame, placeholder_text="Pop")
        self.ga_pop_entry.grid(row=1, column=0, padx=(10, 5), pady=10, sticky="ew")
        self.ga_pop_entry.insert(0, str(DEFAULT_GA_POPULATION))
        
        self.ga_gen_entry = ctk.CTkEntry(self.ga_frame, placeholder_text="Gen")
        self.ga_gen_entry.grid(row=1, column=1, padx=(5, 10), pady=10, sticky="ew")
        self.ga_gen_entry.insert(0, str(DEFAULT_GA_GENERATIONS))

        ctk.CTkLabel(self.ga_frame, text="Mutation Rate:", font=ctk.CTkFont(size=11)).grid(row=2, column=0)
        self.ga_mut_entry = ctk.CTkEntry(self.ga_frame, placeholder_text="Rate")
        self.ga_mut_entry.grid(row=2, column=1, padx=10, pady=(0, 10), sticky="ew")
        self.ga_mut_entry.insert(0, str(DEFAULT_GA_MUTATION_RATE))

    def setup_sa_params(self):
        self.sa_frame = ctk.CTkFrame(self.param_container)
        self.sa_frame.pack(pady=5, fill="x", padx=10)
        self.sa_frame.grid_columnconfigure((0, 1), weight=1)
        
        ctk.CTkLabel(self.sa_frame, text="SA: Initial Temp & Iterations", font=ctk.CTkFont(size=12)).grid(row=0, column=0, columnspan=2, pady=(5, 0))
        self.sa_temp_entry = ctk.CTkEntry(self.sa_frame, placeholder_text="Temp")
        self.sa_temp_entry.grid(row=1, column=0, padx=(10, 5), pady=10, sticky="ew")
        self.sa_temp_entry.insert(0, str(DEFAULT_SA_TEMP))
        
        self.sa_iter_entry = ctk.CTkEntry(self.sa_frame, placeholder_text="Iter")
        self.sa_iter_entry.grid(row=1, column=1, padx=(5, 10), pady=10, sticky="ew")
        self.sa_iter_entry.insert(0, str(DEFAULT_SA_ITERATIONS))

        ctk.CTkLabel(self.sa_frame, text="Cooling Rate:", font=ctk.CTkFont(size=11)).grid(row=2, column=0)
        self.sa_cool_entry = ctk.CTkEntry(self.sa_frame, placeholder_text="Cool")
        self.sa_cool_entry.grid(row=2, column=1, padx=10, pady=(0, 10), sticky="ew")
        self.sa_cool_entry.insert(0, str(DEFAULT_SA_COOLING))

    def setup_aco_params(self):
        self.aco_frame = ctk.CTkFrame(self.param_container)
        self.aco_frame.pack(pady=5, fill="x", padx=10)
        self.aco_frame.grid_columnconfigure((0, 1), weight=1)
        
        ctk.CTkLabel(self.aco_frame, text="ACO: Ants & Iterations", font=ctk.CTkFont(size=12)).grid(row=0, column=0, columnspan=2, pady=(5, 0))
        self.aco_ants_entry = ctk.CTkEntry(self.aco_frame, placeholder_text="Ants")
        self.aco_ants_entry.grid(row=1, column=0, padx=(10, 5), pady=5, sticky="ew")
        self.aco_ants_entry.insert(0, "20")
        
        self.aco_iter_entry = ctk.CTkEntry(self.aco_frame, placeholder_text="Iter")
        self.aco_iter_entry.grid(row=1, column=1, padx=(5, 10), pady=5, sticky="ew")
        self.aco_iter_entry.insert(0, "100")

        ctk.CTkLabel(self.aco_frame, text="Alpha (Pheromone) & Beta (Dist)", font=ctk.CTkFont(size=11)).grid(row=2, column=0, columnspan=2)
        self.aco_alpha_entry = ctk.CTkEntry(self.aco_frame, placeholder_text="Alpha")
        self.aco_alpha_entry.grid(row=3, column=0, padx=(10, 5), pady=(0, 10), sticky="ew")
        self.aco_alpha_entry.insert(0, "1.0")

        self.aco_beta_entry = ctk.CTkEntry(self.aco_frame, placeholder_text="Beta")
        self.aco_beta_entry.grid(row=3, column=1, padx=(5, 10), pady=(0, 10), sticky="ew")
        self.aco_beta_entry.insert(0, "2.0")

    def import_cities(self):
        file_path = filedialog.askopenfilename(filetypes=[("JSON files", "*.json")])
        if file_path:
            with open(file_path, 'r') as f:
                data = json.load(f)
                self.cities = data['cities']
                self.recompute_matrix()
                self.canvas_route.draw_tsp(self.cities)
                self.master.master.master.log(f"Imported {len(self.cities)} cities from {file_path}")

    def run_algorithm(self):
        if self.dist_matrix is None:
            self.master.master.master.log("⚠️ Please generate or import cities first!")
            return
        if self.worker and self.worker.is_alive():
            return
            
        algo_name = self.algo_var.get()
        self.viz_tabs.set("Route View")
        self.master.master.master.log(f"🚀 RUNNING: {algo_name.upper()}")
        
        try:
            if algo_name == "Genetic Algorithm":
                algo = GeneticAlgorithm(
                    self.dist_matrix, 
                    population_size=int(self.ga_pop_entry.get()), 
                    generations=int(self.ga_gen_entry.get()),
                    mutation_rate=float(self.ga_mut_entry.get())
                )
            elif algo_name == "Simulated Annealing":
                algo = SimulatedAnnealing(
                    self.dist_matrix, 
                    initial_temp=float(self.sa_temp_entry.get()), 
                    iterations=int(self.sa_iter_entry.get()),
                    cooling_rate=float(self.sa_cool_entry.get())
                )
            elif algo_name == "Nearest Neighbor":
                algo = NearestNeighbor(self.dist_matrix)
            else:
                algo = AntColonyOptimization(
                    self.dist_matrix, 
                    n_ants=int(self.aco_ants_entry.get()), 
                    n_iterations=int(self.aco_iter_entry.get()),
                    alpha=float(self.aco_alpha_entry.get()),
                    beta=float(self.aco_beta_entry.get())
                )
        except ValueError:
            self.master.master.master.log("⚠️ Invalid parameters! Please enter numeric values.")
            return
            
        self.worker = AlgorithmWorker(
            algo.run, 
            on_progress=self._throttled_update_viz, 
            on_complete=lambda res: self.after(0, self.finish_algo, res),
            get_delay=lambda: max(self.speed_slider.get(), 0.001)
        )
        self.worker.start()

    def _throttled_update_viz(self, *args):
        import time
        now = time.time()
        if not hasattr(self, '_last_viz_time'):
            self._last_viz_time = 0
            
        if now - self._last_viz_time > 0.033: # Max ~30 frames per second
            self._last_viz_time = now
            self.after(0, self.update_viz, *args)

    def stop_algorithm(self):
        if self.worker:
            self.master.master.master.log("⚠️ STOPPING OPERATION... PLEASE WAIT")
            self.worker.stop()

    def update_viz(self, step, best_route, best_dist):
        app = self.master.master.master
        # Skip drawing if performance mode is enabled
        if not app.app_settings.get("performance_mode", False):
            self.canvas_route.draw_tsp(self.cities, best_route)
        
        # Log as verbose
        algo_name = self.algo_var.get()
        app.log(f"🔍 {algo_name.upper()} | STEP {step} | BEST DIST: {best_dist:.2f} | ROUTE LEN: {len(best_route)}", is_verbose=True)

    def finish_algo(self, results):
        app = self.master.master.master
        if results:
            best_route, best_dist, exec_time, history = results
            self.canvas_route.draw_tsp(self.cities, best_route)
            self.canvas_conv.draw_convergence(history)
            self.canvas_perf.draw_performance(history)
            app.log(f"✅ FINISHED: {best_dist:.2f} in {exec_time:.2f}s")
            app.play_completion_sound()
        else:
            app.log("⚠️ Algorithm failed or interrupted")

    def recompute_matrix(self):
        num = len(self.cities)
        self.dist_matrix = np.zeros((num, num))
        for i in range(num):
            for j in range(num):
                c1, c2 = self.cities[i], self.cities[j]
                self.dist_matrix[i][j] = np.sqrt((c1[0]-c2[0])**2 + (c1[1]-c2[1])**2)

    def on_cities_change(self, value):
        self.reset_problem()

    def reset_problem(self, silent=False):
        num = int(self.num_cities_slider.get())
        self.cities = [(random.uniform(0, 100), random.uniform(0, 100)) for _ in range(num)]
        self.recompute_matrix()
        self.canvas_route.draw_tsp(self.cities)
        if not silent:
            self.master.master.master.log(f"Generated {num} cities")

    def run_benchmark(self):
        """Runs all algorithms and compares them."""
        if self.dist_matrix is None:
            self.master.master.master.log("⚠️ Please generate or import cities first!")
            return
        if self.worker and self.worker.is_alive():
            self.master.master.master.log("⚠️ An algorithm is already running! Please stop it first.")
            return
        
        self.benchmark_results = {}
        self.viz_tabs.set("Benchmarking")
        self.master.master.master.log("🚀 INITIALIZING FULL TRIPLE BENCHMARK...")
        
        try:
            pop = int(self.ga_pop_entry.get())
            gens = int(self.ga_gen_entry.get())
            mut = float(self.ga_mut_entry.get())
            temp = float(self.sa_temp_entry.get())
            iters = int(self.sa_iter_entry.get())
            cool = float(self.sa_cool_entry.get())
            ants = int(self.aco_ants_entry.get())
            aco_iters = int(self.aco_iter_entry.get())
            alpha = float(self.aco_alpha_entry.get())
            beta = float(self.aco_beta_entry.get())
        except ValueError:
            self.master.master.master.log("⚠️ Invalid parameters! Please enter numeric values.")
            return
        
        class ComplexBenchThread(threading.Thread):
            def __init__(self, task_func):
                super().__init__(daemon=True)
                self.task_func = task_func
                self._is_alive = True
            def run(self):
                try:
                    self.task_func()
                finally:
                    self._is_alive = False
            def is_alive(self):
                return self._is_alive
            def stop(self):
                self._is_alive = False

        # We will run this in a background thread to prevent blocking the UI
        def benchmark_task():
            import time
            def yield_cb(*args):
                if not self.worker.is_alive():
                    raise InterruptedError("Stopped by user")
                time.sleep(0.001)
            
            try:
                # Run GA
                self.after(0, lambda: self.master.master.master.log("Running GA part of benchmark..."))
                ga = GeneticAlgorithm(self.dist_matrix, population_size=pop, generations=gens, mutation_rate=mut)
                route_ga, dist_ga, time_ga, hist_ga = ga.run(callback=yield_cb)
                self.benchmark_results['GA'] = {'time': time_ga, 'cost': dist_ga}
                
                # Run SA
                self.after(0, lambda: self.master.master.master.log("Running SA part of benchmark..."))
                sa = SimulatedAnnealing(self.dist_matrix, initial_temp=temp, iterations=iters, cooling_rate=cool)
                route_sa, dist_sa, time_sa, hist_sa = sa.run(callback=yield_cb)
                self.benchmark_results['SA'] = {'time': time_sa, 'cost': dist_sa}

                # Run ACO
                self.after(0, lambda: self.master.master.master.log("Running ACO part of benchmark..."))
                aco = AntColonyOptimization(self.dist_matrix, n_ants=ants, n_iterations=aco_iters, alpha=alpha, beta=beta)
                route_aco, dist_aco, time_aco, hist_aco = aco.run(callback=yield_cb)
                self.benchmark_results['ACO'] = {'time': time_aco, 'cost': dist_aco}

                # Run NN
                self.after(0, lambda: self.master.master.master.log("Running NN part of benchmark..."))
                nn = NearestNeighbor(self.dist_matrix)
                route_nn, dist_nn, time_nn, hist_nn = nn.run(callback=yield_cb)
                self.benchmark_results['NN'] = {'time': time_nn, 'cost': dist_nn}
                
                self.after(0, update_ui)
            except InterruptedError:
                self.after(0, lambda: self.master.master.master.log("⚠️ Benchmark Interrupted."))

        def update_ui():
            self.canvas_bench.draw_benchmark(self.benchmark_results)
            self.master.master.master.log("✅ Benchmark complete. Check 'Benchmarking' tab.")

        self.worker = ComplexBenchThread(benchmark_task)
        self.worker.start()

    def run_complex_benchmark(self):
        """Varies N and measures time for all algos in a background thread."""
        if self.worker and self.worker.is_alive():
            self.master.master.master.log("⚠️ An algorithm is already running! Please stop it first.")
            return
            
        def benchmark_task(callback=None):
            n_values = [10, 20, 30, 40, 50]
            complex_results = {
                'GA': {'N': [], 'Time': []},
                'SA': {'N': [], 'Time': []},
                'ACO': {'N': [], 'Time': []},
                'NN': {'N': [], 'Time': []}
            }
            
            try:
                pop = int(self.ga_pop_entry.get())
                gens = int(self.ga_gen_entry.get())
                mut = float(self.ga_mut_entry.get())
                temp = float(self.sa_temp_entry.get())
                iters = int(self.sa_iter_entry.get())
                cool = float(self.sa_cool_entry.get())
                ants = int(self.aco_ants_entry.get())
                aco_iters = int(self.aco_iter_entry.get())
                alpha = float(self.aco_alpha_entry.get())
                beta = float(self.aco_beta_entry.get())
            except ValueError:
                if callback: callback("⚠️ Invalid parameters! Please enter numeric values.", None)
                return None
            
            for n in n_values:
                # Log via callback to main thread
                if callback: callback(f"Testing N={n}...", complex_results)
                
                temp_cities = [(random.uniform(0, 100), random.uniform(0, 100)) for _ in range(n)]
                temp_matrix = np.zeros((n, n))
                for i in range(n):
                    for j in range(n):
                        c1, c2 = temp_cities[i], temp_cities[j]
                        temp_matrix[i][j] = np.sqrt((c1[0]-c2[0])**2 + (c1[1]-c2[1])**2)
                
                import time
                def yield_cb(*args):
                    if not self.worker.is_alive():
                        raise InterruptedError("Stopped by user")
                    time.sleep(0.001)
                    
                # Run Algos
                ga = GeneticAlgorithm(temp_matrix, population_size=pop, generations=gens, mutation_rate=mut)
                _, _, t_ga, _ = ga.run(callback=yield_cb)
                complex_results['GA']['N'].append(n)
                complex_results['GA']['Time'].append(t_ga)
                
                sa = SimulatedAnnealing(temp_matrix, initial_temp=temp, iterations=iters, cooling_rate=cool)
                _, _, t_sa, _ = sa.run(callback=yield_cb)
                complex_results['SA']['N'].append(n)
                complex_results['SA']['Time'].append(t_sa)
                
                aco = AntColonyOptimization(temp_matrix, n_ants=ants, n_iterations=aco_iters, alpha=alpha, beta=beta)
                _, _, t_aco, _ = aco.run(callback=yield_cb)
                complex_results['ACO']['N'].append(n)
                complex_results['ACO']['Time'].append(t_aco)

                nn = NearestNeighbor(temp_matrix)
                _, _, t_nn, _ = nn.run(callback=yield_cb)
                complex_results['NN']['N'].append(n)
                complex_results['NN']['Time'].append(t_nn)
                
            return complex_results

        self.viz_tabs.set("Complexity")
        self.master.master.master.log("🚀 STARTING ASYNC COMPLEX N-VARIANCE ANALYSIS...")
        
        def on_progress(msg, results):
            self.master.master.master.log(msg)
            self.canvas_complexity.draw_complexity(results)
            
        def on_complete(final_results):
            if final_results:
                self.canvas_complexity.draw_complexity(final_results)
                self.master.master.master.log("✅ Complex Analysis Complete!")
            else:
                self.master.master.master.log("⚠️ Complex Analysis Failed.")

        import threading
        class ComplexBenchThread(threading.Thread):
            def __init__(self, task_func):
                super().__init__(daemon=True)
                self.task_func = task_func
                self._is_alive = True
            def run(self):
                try:
                    self.task_func()
                finally:
                    self._is_alive = False
            def is_alive(self):
                return self._is_alive
            def stop(self):
                self._is_alive = False

        def thread_run():
            try:
                res = benchmark_task(callback=lambda m, r: self.after(0, on_progress, m, r))
                self.after(0, on_complete, res)
            except InterruptedError:
                self.after(0, lambda: self.master.master.master.log("⚠️ Complex Analysis Interrupted."))
            except Exception as e:
                err_msg = str(e)
                self.after(0, lambda msg=err_msg: self.master.master.master.log(f"Error: {msg}"))

        self.worker = ComplexBenchThread(thread_run)
        self.worker.start()

    def save_matrix(self):
        """Saves the adjacency matrix to a file."""
        if self.dist_matrix is None:
            self.master.master.master.log("⚠️ No matrix to save!")
            return
            
        file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if file_path:
            np.savetxt(file_path, self.dist_matrix, fmt="%.2f")
            self.master.master.master.log(f"Adjacency matrix saved to {file_path}")

    def show_tutorial(self):
        from src.components.tutorial import TutorialWindow
        steps = [
            {"icon": "🎲", "title": "Generate or Import", "text": "Start by selecting the number of cities and clicking 'GENERATE CITIES', or import your own JSON dataset."},
            {"icon": "⚙️", "title": "Tune the Math", "text": "Select your algorithm (GA, SA, ACO) and configure the specific hyper-parameters in the dynamic panels below."},
            {"icon": "▶️", "title": "Run & Visualize", "text": "Use the bottom control bar to Play, Pause, or Stop. Watch the live path optimization in the 'Route View' tab!"},
            {"icon": "📊", "title": "Analyze Results", "text": "Check the 'Convergence' and 'Performance' tabs to evaluate the algorithm's efficiency, or run a 'BENCHMARK ALL' for a complete showdown."}
        ]
        TutorialWindow(self, steps=steps, title="TSP Tutorial")
