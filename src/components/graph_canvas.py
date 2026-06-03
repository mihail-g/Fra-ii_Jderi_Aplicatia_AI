import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

class GraphCanvas(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.figure, self.ax = plt.subplots(figsize=(5, 4), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self._apply_theme()

    def _apply_theme(self):
        try:
            app = self.winfo_toplevel()
            mode = app.app_settings.get("appearance_mode", "Dark")
        except Exception:
            mode = "Dark"
        
        bg_color = "#09090b" if mode == "Cyberpunk" else "#2b2b2b"
        text_color = "#00f0ff" if mode == "Cyberpunk" else "white"
        
        self.figure.patch.set_facecolor(bg_color)
        self.ax.set_facecolor(bg_color)
        self.ax.tick_params(colors=text_color)
        for spine in self.ax.spines.values():
            spine.set_edgecolor(text_color)
            
        return mode, text_color

    def draw_tsp(self, cities, route=None):
        self.ax.clear()
        mode, text_color = self._apply_theme()
        x = [c[0] for c in cities]
        y = [c[1] for c in cities]
        
        try:
            app = self.winfo_toplevel()
            node_size = app.app_settings.get("node_size", 50)
            edge_width = app.app_settings.get("edge_width", 2)
            accent_color = app.app_settings.get("accent_color", "#e74c3c")
        except Exception:
            node_size = 50
            edge_width = 2
            accent_color = "#e74c3c"

        node_color = '#fcee0a' if mode == 'Cyberpunk' else '#3498db'
        node_edge = '#00f0ff' if mode == 'Cyberpunk' else 'white'
        self.ax.scatter(x, y, color=node_color, s=node_size, zorder=5, edgecolors=node_edge, linewidth=1)
        
        if route:
            rx = [cities[i][0] for i in route] + [cities[route[0]][0]]
            ry = [cities[i][1] for i in route] + [cities[route[0]][1]]
            # If accent is the default pink, use Matrix green in Cyberpunk mode for variety
            path_color = '#00ff41' if mode == 'Cyberpunk' and accent_color == '#ff007f' else accent_color
            self.ax.plot(rx, ry, color=path_color, alpha=0.8, linewidth=edge_width, zorder=4)
            
        self.ax.set_title("TSP Route Visualization", color=text_color, fontsize=12, pad=10)
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        self.canvas.draw()

    def draw_convergence(self, history, title="Convergence History"):
        self.ax.clear()
        mode, text_color = self._apply_theme()
        if history and isinstance(history[0], (list, tuple)):
            costs = [h[1] for h in history]
        else:
            costs = history
            
        line_color = '#00f0ff' if mode == 'Cyberpunk' else '#2ecc71'
        self.ax.plot(costs, color=line_color, linewidth=2)
        self.ax.set_title(title, color=text_color, fontsize=12, pad=10)
        self.ax.set_xlabel("Iterations / Generations", color=text_color)
        self.ax.set_ylabel("Best Cost (Distance)", color=text_color)
        self.ax.grid(True, linestyle='--', alpha=0.3, color=text_color)
        self.canvas.draw()

    def draw_performance(self, history, title="Performance: Cost vs. Time"):
        self.ax.clear()
        mode, text_color = self._apply_theme()
        if not history or not isinstance(history[0], (list, tuple)):
            self.ax.text(0.5, 0.5, "Time data not available", color=text_color, ha='center')
        else:
            times = [h[0] for h in history]
            costs = [h[1] for h in history]
            line_color = '#ff003c' if mode == 'Cyberpunk' else '#f1c40f'
            self.ax.plot(times, costs, color=line_color, linewidth=2)
            self.ax.set_title(title, color=text_color, fontsize=12, pad=10)
            self.ax.set_xlabel("Elapsed Time (s)", color=text_color)
            self.ax.set_ylabel("Best Cost (Distance)", color=text_color)
            self.ax.grid(True, linestyle='--', alpha=0.3, color=text_color)
        self.canvas.draw()
        
    def draw_benchmark(self, data):
        self.figure.clear()
        self.ax = self.figure.add_subplot(111)
        mode, text_color = self._apply_theme()
        
        algos = list(data.keys())
        times = [d['time'] for d in data.values()]
        costs = [d['cost'] for d in data.values()]
        
        x = np.arange(len(algos))
        width = 0.35
        
        ax2 = self.ax.twinx()
        ax2.tick_params(colors=text_color)
        for spine in ax2.spines.values():
            spine.set_edgecolor(text_color)
        
        time_color = '#00f0ff' if mode == 'Cyberpunk' else '#3498db'
        cost_color = '#fcee0a' if mode == 'Cyberpunk' else '#e67e22'
        
        self.ax.bar(x - width/2, times, width, label='Time (s)', color=time_color)
        ax2.bar(x + width/2, costs, width, label='Cost', color=cost_color)
        
        self.ax.set_ylabel('Execution Time (s)', color=time_color)
        ax2.set_ylabel('Best Cost', color=cost_color)
        self.ax.set_title('Performance Comparison', color=text_color, fontsize=12, pad=10)
        self.ax.set_xticks(x)
        self.ax.set_xticklabels(algos, color=text_color)
        
        lines, labels = self.ax.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        self.ax.legend(lines + lines2, labels + labels2, loc='upper center', bbox_to_anchor=(0.5, -0.15), ncol=2)
        
        self.figure.tight_layout()
        self.canvas.draw()

    def draw_complexity(self, results):
        self.ax.clear()
        mode, text_color = self._apply_theme()
        
        if mode == 'Cyberpunk':
            colors = ['#00f0ff', '#ff003c', '#fcee0a', '#00ff41']
        else:
            colors = ['#3498db', '#e74c3c', '#2ecc71']
            
        for i, (algo, data) in enumerate(results.items()):
            self.ax.plot(data['N'], data['Time'], label=algo, color=colors[i % len(colors)], marker='o', linewidth=2)
            
        self.ax.set_title("Complexity Analysis: Time vs. N", color=text_color, fontsize=12, pad=10)
        self.ax.set_xlabel("Number of Cities (N)", color=text_color)
        self.ax.set_ylabel("Execution Time (s)", color=text_color)
        self.ax.legend()
        self.ax.grid(True, linestyle='--', alpha=0.3, color=text_color)
        self.canvas.draw()

    def draw_nlp_stats(self, common_words):
        self.ax.clear()
        mode, text_color = self._apply_theme()
        
        if not common_words:
            self.ax.text(0.5, 0.5, "No data to visualize", color=text_color, ha='center')
            self.canvas.draw()
            return

        words = [w[0] for w in common_words]
        counts = [w[1] for w in common_words]
        
        bar_color = '#ff003c' if mode == 'Cyberpunk' else '#9b59b6'
        self.ax.barh(words, counts, color=bar_color)
        self.ax.set_title("Most Common Tokens", color=text_color, fontsize=12)
        self.ax.invert_yaxis()
        self.ax.tick_params(axis='both', which='major', labelsize=10)
        self.figure.tight_layout()
        self.canvas.draw()
