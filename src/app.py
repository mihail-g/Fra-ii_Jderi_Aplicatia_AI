import datetime

import customtkinter as ctk
from PIL import Image

from src.utils.config import APP_NAME, ACCENT_COLOR, SIDEBAR_COLOR
from src.utils.settings_manager import SettingsManager
from src.views.about_tab import AboutView
from src.views.home_tab import HomeView
from src.views.nlp_tab import NLPView
from src.views.search_tab import SearchView
from src.views.settings_tab import SettingsView
from src.views.tsp_tab import TSPView
from src.views.llm_tab import LLMView


class JderuAIApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Load Persistent Settings FIRST
        self.app_settings = SettingsManager.load()

        # Hide the main window immediately to prevent flashing before the splash screen
        self.withdraw()

        self.title(APP_NAME)
        self.geometry("1300x900")

        # Dedicated close handler
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        # Configure grid layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # 1. Sidebar (Persistent)
        self.sidebar_visible = True
        self.sidebar_frame = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")

        # Logo Section (Top of Sidebar)
        self.logo_container = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        self.logo_container.grid(row=0, column=0, pady=(20, 30))

        logo_path = "assets/logo.ico"
        current_accent = self.app_settings.get("accent_color", ACCENT_COLOR)
        try:
            pil_logo = Image.open(logo_path)
            self.ctk_logo = ctk.CTkImage(
                light_image=pil_logo, dark_image=pil_logo, size=(100, 100)
            )
            self.logo_btn = ctk.CTkButton(
                self.logo_container,
                image=self.ctk_logo,
                text="",
                fg_color="transparent",
                hover_color=("gray85", "gray25"),
                width=100,
                height=100,
                cursor="hand2",
                command=lambda: self.select_frame("home"),
            )
            try:
                self.iconbitmap(logo_path)
            except Exception:
                pass
        except Exception:
            self.logo_btn = ctk.CTkButton(
                self.logo_container,
                text="JderuAI",
                font=ctk.CTkFont(size=24, weight="bold"),
                width=100,
                height=100,
                corner_radius=15,
                fg_color=current_accent,
                text_color="white",
                cursor="hand2",
                command=lambda: self.select_frame("home"),
            )

        self.logo_btn.pack()

        # Navigation Definitions
        self.top_nav_items = [
            {"id": "tsp", "icon": "🛣", "label": "TSP Visualizer"},
            {"id": "search", "icon": "🔍", "label": "Informed Search"},
            {"id": "nlp", "icon": "🔤", "label": "NLP Tool"},
            {"id": "llm", "icon": "🤖", "label": "Local LLM"},
        ]
        self.bottom_nav_items = [
            {"id": "settings", "icon": "⚙", "label": "Settings"},
            {"id": "about", "icon": "🛈", "label": "About"},
        ]  # 🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈🛈

        # Navigation Buttons mapping (holds both main and mini buttons to keep state synced)
        self.nav_buttons = {}
        self.mini_nav_buttons = {}

        for i, item in enumerate(self.top_nav_items):
            btn = ctk.CTkButton(
                self.sidebar_frame,
                text=f"{item['icon']} {item['label']}",
                anchor="w",
                height=45,
                command=lambda n=item["id"]: self.select_frame(n),
            )
            btn.grid(row=i + 1, column=0, padx=10, pady=5, sticky="ew")
            self.nav_buttons[item["id"]] = btn

        # Spacer to push bottom items down (only row 4 gets weight)
        self.sidebar_frame.grid_rowconfigure(4, weight=1)

        # Removed the grid_rowconfigure(6, weight=1) that was separating the bottom items!
        for i, item in enumerate(self.bottom_nav_items):
            btn = ctk.CTkButton(
                self.sidebar_frame,
                text=f"{item['icon']} {item['label']}",
                anchor="w",
                height=45,
                command=lambda n=item["id"]: self.select_frame(n),
            )
            btn.grid(row=i + 5, column=0, padx=10, pady=5, sticky="ew")
            self.nav_buttons[item["id"]] = btn

        # Toggle Button (Bottom of Sidebar)
        self.toggle_sidebar_btn = ctk.CTkButton(
            self.sidebar_frame,
            text="◂",
            height=40,
            fg_color="transparent",
            hover_color=("gray85", "gray25"),
            text_color=("gray10", "gray90"),
            border_width=0,
            font=ctk.CTkFont(size=30, weight="bold"),
            command=self.toggle_sidebar,
        )
        self.toggle_sidebar_btn.grid(row=7, column=0, padx=15, pady=20, sticky="s")

        # 2. Main Area
        self.main_area = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_area.grid(row=0, column=1, sticky="nsew")
        self.main_area.grid_columnconfigure(0, weight=1)
        self.main_area.grid_rowconfigure(
            0, weight=1
        )  # Main container gets all vertical space
        self.main_area.grid_rowconfigure(
            1, weight=0
        )  # Console gets exactly what it asks for

        # 3. Status Bar (Moved to bottom of Main Area)
        self.status_bar_frame = ctk.CTkFrame(
            self.main_area, height=30, corner_radius=0, fg_color=SIDEBAR_COLOR
        )
        self.status_bar_frame.grid(row=2, column=0, sticky="ew")

        self.status_dot = ctk.CTkLabel(
            self.status_bar_frame,
            text="●",
            text_color="#2ecc71",
            font=ctk.CTkFont(size=14),
        )
        self.status_dot.pack(side="left", padx=(20, 5))

        self.status_label = ctk.CTkLabel(
            self.status_bar_frame,
            text="READY",
            font=ctk.CTkFont(size=11, weight="bold"),
        )
        self.status_label.pack(side="left")

        self.version_label = ctk.CTkLabel(
            self.status_bar_frame,
            text="v:0.0.1 Beta",
            font=ctk.CTkFont(size=10),
            text_color="gray",
        )
        self.version_label.pack(side="right", padx=20)

        # 5. Main Container
        self.main_container = ctk.CTkFrame(self.main_area, corner_radius=15)
        self.main_container.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        self.main_container.grid_columnconfigure(0, weight=1)
        self.main_container.grid_rowconfigure(0, weight=1)

        # 6. Console & Bottom Row
        self.bottom_row_frame = ctk.CTkFrame(self.main_area, fg_color="transparent")
        self.bottom_row_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 20))
        self.bottom_row_frame.grid_columnconfigure(0, weight=1)

        self.console_visible = False
        self.console_frame = ctk.CTkFrame(
            self.bottom_row_frame,
            height=45,
            corner_radius=15,
            border_width=1,
            border_color=("gray80", "gray30"),
        )
        self.console_frame.grid(row=0, column=0, sticky="ew")
        self.console_frame.grid_propagate(False)

        self.console_header = ctk.CTkFrame(
            self.console_frame, height=35, fg_color="transparent"
        )
        self.console_header.pack(fill="x", padx=10, pady=2)

        ctk.CTkLabel(
            self.console_header,
            text="TERMINAL OUTPUT",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=("gray40", "gray60"),
        ).pack(side="left", padx=5)

        self.toggle_console_btn = ctk.CTkButton(
            self.console_header,
            text="Expand ▲",
            width=80,
            height=22,
            fg_color=("gray90", "gray25"),
            font=ctk.CTkFont(size=10),
            command=self.toggle_console,
        )
        self.toggle_console_btn.pack(side="right", padx=5)

        self.clear_console_btn = ctk.CTkButton(
            self.console_header,
            text="Clear 🗑",
            width=60,
            height=22,
            fg_color=("gray90", "gray25"),
            font=ctk.CTkFont(size=10),
            command=self.clear_console,
        )
        self.clear_console_btn.pack(side="right", padx=5)

        self.console_text = ctk.CTkTextbox(
            self.console_frame,
            font=ctk.CTkFont(family="monospace", size=11),
            fg_color="transparent",
            border_width=0,
        )

        # 7. Setup Empty Views Frame
        self.frames = {}
        
        # Apply initial scaling
        scaling_float = int(self.app_settings.get("ui_scaling", "100%").replace("%", "")) / 100
        ctk.set_widget_scaling(scaling_float)
        # Apply initial theme
        initial_theme = self.app_settings.get("appearance_mode", "Dark")
        if initial_theme == "Cyberpunk":
            ctk.set_appearance_mode("Dark")
            # We delay apply_cyberpunk_theme until after views are initialized to ensure all frames exist
        else:
            ctk.set_appearance_mode(initial_theme)

    def initialize_views(self, progress_callback=None):
        """Loads heavy components incrementally for real splash screen feedback."""
        views_to_load = [
            ("home", HomeView, "Building Home Environment..."),
            ("tsp", TSPView, "Loading Visualizers and Math Engine..."),
            ("search", SearchView, "Initializing Graph Components..."),
            ("nlp", NLPView, "Loading NLP Dictionaries..."),
            ("llm", LLMView, "Loading LLM Interface..."),
            ("settings", SettingsView, "Loading User Configurations..."),
            ("about", AboutView, "Processing Assets..."),
        ]

        for i, (name, view_class, msg) in enumerate(views_to_load):
            if progress_callback:
                progress_callback(msg, (i + 1) / len(views_to_load))
            self.frames[name] = view_class(self.main_container, fg_color="transparent")
            self.update()  # Keep UI responsive during loading

        self.apply_accent_color()
        if self.app_settings.get("appearance_mode") == "Cyberpunk":
            self.apply_cyberpunk_theme()
            
        self.select_frame("home")
        if progress_callback:
            progress_callback("Ready!", 1.0)

    def toggle_sidebar(self):
        if self.sidebar_visible:
            self.sidebar_frame.grid_forget()
            self.sidebar_visible = False

            # Create a slim mini-sidebar
            self.mini_sidebar = ctk.CTkFrame(self, width=60, corner_radius=0)
            self.mini_sidebar.grid(row=0, column=0, sticky="nsew")

            # Mini Home logo
            home_btn = ctk.CTkButton(
                self.mini_sidebar,
                text="J",
                width=40,
                height=40,
                font=ctk.CTkFont(size=20, weight="bold"),
                fg_color=self.app_settings.get("accent_color", ACCENT_COLOR),
                text_color="white",
                corner_radius=10,
                command=lambda: self.select_frame("home"),
            )
            home_btn.grid(row=0, column=0, pady=(20, 30), padx=10)

            # Top nav mini buttons
            for i, item in enumerate(self.top_nav_items):
                btn = ctk.CTkButton(
                    self.mini_sidebar,
                    text=item["icon"],
                    width=40,
                    height=40,
                    font=ctk.CTkFont(size=20),
                    anchor="center",
                    fg_color="transparent",
                    text_color=("gray10", "gray90"),
                    command=lambda n=item["id"]: self.select_frame(n),
                )
                btn.grid(row=i + 1, column=0, pady=5, padx=10)
                self.mini_nav_buttons[item["id"]] = btn

            # Spacer to push bottom items down
            self.mini_sidebar.grid_rowconfigure(4, weight=1)

            # Bottom nav mini buttons
            for i, item in enumerate(self.bottom_nav_items):
                btn = ctk.CTkButton(
                    self.mini_sidebar,
                    text=item["icon"],
                    width=40,
                    height=40,
                    font=ctk.CTkFont(size=20),
                    anchor="center",
                    fg_color="transparent",
                    text_color=("gray10", "gray90"),
                    command=lambda n=item["id"]: self.select_frame(n),
                )
                btn.grid(row=i + 5, column=0, pady=5, padx=10)
                self.mini_nav_buttons[item["id"]] = btn

            # Hamburger toggle button at the very bottom
            self.menu_button = ctk.CTkButton(
                self.mini_sidebar,
                text="☰",
                width=40,
                height=40,
                fg_color="transparent",
                text_color=("gray10", "gray90"),
                hover_color=("gray85", "gray25"),
                font=ctk.CTkFont(size=22, weight="bold"),
                command=self.toggle_sidebar,
            )
            self.menu_button.grid(row=7, column=0, pady=20, padx=10, sticky="s")

            # Re-apply active state to mini buttons
            # We call select_frame with the currently visible frame to highlight it in the mini sidebar
            current_frame = next(
                (name for name, frame in self.frames.items() if frame.winfo_ismapped()),
                "home",
            )
            self.select_frame(current_frame)
        else:
            if hasattr(self, "mini_sidebar"):
                self.mini_sidebar.grid_forget()
                self.mini_sidebar.destroy()
                self.mini_nav_buttons.clear()
            self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
            self.sidebar_visible = True

    def toggle_console(self):
        if self.console_visible:
            self.console_text.pack_forget()
            self.console_frame.configure(height=45)
            self.toggle_console_btn.configure(text="Expand ▲")
            self.console_visible = False
        else:
            self.console_frame.configure(height=250)
            self.console_text.pack(fill="both", expand=True, padx=10, pady=(5, 10))
            self.toggle_console_btn.configure(text="Collapse ▼")
            self.console_visible = True

    def clear_console(self):
        if hasattr(self, "console_text"):
            self.console_text.delete("1.0", "end")
            self.log("Console cleared.")

    def select_frame(self, name):
        current_accent = self.app_settings.get("accent_color", ACCENT_COLOR)
        hover_color = self._get_hover_color(current_accent)
        is_cyber = self.app_settings.get("appearance_mode") == "Cyberpunk"
        inactive_text = "#00f0ff" if is_cyber else ("gray10", "gray90")
        inactive_hover = "#1a1a2e" if is_cyber else ("gray85", "gray25")

        # Update Main Sidebar
        for n, btn in self.nav_buttons.items():
            if n == name:
                btn.configure(fg_color=current_accent, text_color="white", hover_color=hover_color)
            else:
                btn.configure(fg_color="transparent", text_color=inactive_text, hover_color=inactive_hover)

        # Update Mini Sidebar if it exists
        for n, btn in self.mini_nav_buttons.items():
            if n == name:
                btn.configure(fg_color=current_accent, text_color="white", hover_color=hover_color)
            else:
                btn.configure(fg_color="transparent", text_color=inactive_text, hover_color=inactive_hover)

        for frame in self.frames.values():
            frame.grid_forget()

        if name in self.frames:
            self.frames[name].grid(row=0, column=0, sticky="nsew")

    def apply_accent_color(self):
        """Broadcasts the new accent color to all major UI components."""
        new_color = self.app_settings.get("accent_color", ACCENT_COLOR)
        
        # Calculate hover colors
        hover_color = self._get_hover_color(new_color)
        transparent_hover = self._get_transparent_hover(new_color)

        # 1. Update Sidebar Navigation (current active frame)
        current_frame = next((name for name, frame in self.frames.items() if frame.winfo_ismapped()), "home")
        self.select_frame(current_frame)
        
        # 2. Update Status Bar
        self.set_status(self.status_label.cget("text"), new_color)

        # 3. Update Logos & Globals
        if hasattr(self, "logo_btn") and self.logo_btn.cget("text") == "JderuAI":
            self.logo_btn.configure(fg_color=new_color, hover_color=hover_color)
            
        if hasattr(self, "toggle_console_btn"):
            self.toggle_console_btn.configure(hover_color=transparent_hover)
        if hasattr(self, "clear_console_btn"):
            self.clear_console_btn.configure(hover_color=transparent_hover)
        
        # 4. Update Individual Views (Recursive scan for accent components)
        if "nlp" in self.frames:
            v = self.frames["nlp"]
            v.analyze_btn.configure(fg_color=new_color, hover_color=hover_color)
            v.summarize_btn.configure(border_color=new_color, hover_color=transparent_hover)
            v.train_btn.configure(fg_color=new_color, hover_color=hover_color)
            v.generate_btn.configure(fg_color=new_color, hover_color=hover_color)
            v.viz_tabs.configure(segmented_button_selected_color=new_color)
            v.import_btn.configure(border_color=new_color, hover_color=transparent_hover)
            v.export_btn.configure(border_color=new_color, hover_color=transparent_hover)
            v.tutorial_btn.configure(fg_color=new_color, hover_color=hover_color)
        
        if "llm" in self.frames:
            v = self.frames["llm"]
            v.current_accent = new_color
            v.hover_color = hover_color
            v.action_btn.configure(fg_color=new_color, hover_color=hover_color)
            v.tutorial_btn.configure(border_color=new_color, hover_color=transparent_hover)
            v.send_btn.configure(fg_color=new_color, hover_color=hover_color)

        if "tsp" in self.frames:
            v = self.frames["tsp"]
            v.viz_tabs.configure(segmented_button_selected_color=new_color)
            v.generate_cities_btn.configure(fg_color=new_color, hover_color=hover_color)
            v.import_btn.configure(border_color=new_color, hover_color=transparent_hover)
            v.export_btn.configure(border_color=new_color, hover_color=transparent_hover)
            v.tutorial_btn.configure(fg_color=new_color, hover_color=hover_color)
            v.benchmark_btn.configure(border_color=new_color, hover_color=transparent_hover)
            v.complex_bench_btn.configure(border_color=new_color, hover_color=transparent_hover)
            # Update control bar reset button to match accent
            v.control_bar.reset_btn.configure(fg_color=new_color, hover_color=hover_color)
            v.algo_menu.configure(fg_color=new_color, button_color=new_color, button_hover_color=hover_color, dropdown_hover_color=hover_color)
            
        if "search" in self.frames:
            v = self.frames["search"]
            v.clear_btn.configure(border_color=new_color, hover_color=transparent_hover)
            v.maze_btn.configure(border_color=new_color, hover_color=transparent_hover)
            v.import_btn.configure(border_color=new_color, hover_color=transparent_hover)
            v.export_btn.configure(border_color=new_color, hover_color=transparent_hover)
            v.tutorial_btn.configure(fg_color=new_color, hover_color=hover_color)
            # Match search run button to accent
            v.start_btn.configure(fg_color=new_color, hover_color=hover_color)
            v.size_menu.configure(fg_color=new_color, button_color=new_color, button_hover_color=hover_color, dropdown_hover_color=hover_color)
            v.algo_menu.configure(fg_color=new_color, button_color=new_color, button_hover_color=hover_color, dropdown_hover_color=hover_color)
            v.mode_menu.configure(fg_color=new_color, button_color=new_color, button_hover_color=hover_color, dropdown_hover_color=hover_color)
            v.diagonal_switch.configure(progress_color=new_color, button_hover_color=hover_color)

        if "home" in self.frames:
            v = self.frames["home"]
            v.update_slide() # Refresh slide indicators
            v.start_btn.configure(fg_color=new_color, hover_color=hover_color)
            v.search_btn.configure(fg_color=new_color, hover_color=hover_color)
            v.about_btn.configure(border_color=new_color, hover_color=transparent_hover)
            if hasattr(v, "collapse_news_btn"):
                v.collapse_news_btn.configure(hover_color=transparent_hover, text_color=new_color)
            if hasattr(v, "show_news_btn"):
                v.show_news_btn.configure(fg_color=new_color, hover_color=hover_color)
            # Update news tags and buttons in news_scroll
            for child in v.news_scroll.winfo_children():
                if isinstance(child, ctk.CTkFrame):
                    try:
                        top_bar = child.winfo_children()[0]
                        lbl_tag = top_bar.winfo_children()[1]
                        lbl_tag.configure(text_color=new_color)
                        
                        if len(child.winfo_children()) >= 3:
                            read_btn = child.winfo_children()[2]
                            if isinstance(read_btn, ctk.CTkButton):
                                read_btn.configure(fg_color=new_color, hover_color=hover_color)
                    except Exception:
                        continue

        if "settings" in self.frames:
            v = self.frames["settings"]
            v.node_slider.configure(button_color=new_color, button_hover_color=hover_color)
            v.edge_slider.configure(button_color=new_color, button_hover_color=hover_color)
            v.perf_switch.configure(progress_color=new_color, button_hover_color=hover_color)
            v.news_switch.configure(progress_color=new_color, button_hover_color=hover_color)
            v.verbose_switch.configure(progress_color=new_color, button_hover_color=hover_color)
            v.sound_switch.configure(progress_color=new_color, button_hover_color=hover_color)
            v.accent_option.configure(button_color=new_color, button_hover_color=hover_color, dropdown_hover_color=hover_color)
            v.theme_option.configure(button_color=new_color, button_hover_color=hover_color, dropdown_hover_color=hover_color)
            v.scaling_option.configure(button_color=new_color, button_hover_color=hover_color, dropdown_hover_color=hover_color)
            v.lang_option.configure(button_color=new_color, button_hover_color=hover_color, dropdown_hover_color=hover_color)

        if "about" in self.frames:
            v = self.frames["about"]
            v.team_name.configure(text_color=new_color)
            v.license_badge.configure(fg_color=new_color, hover_color=hover_color)
            if hasattr(v, "members_grid"):
                for card in v.members_grid.winfo_children():
                    try:
                        # Update child labels
                        for child in card.winfo_children():
                            if isinstance(child, ctk.CTkLabel) and child.cget("text") != "":
                                if len(child.cget("text")) > 15: # Name
                                    pass # Default text color
                        
                        btn_frame = card.winfo_children()[-1]
                        for btn in btn_frame.winfo_children():
                            if isinstance(btn, ctk.CTkButton):
                                btn.configure(border_color=new_color, hover_color=transparent_hover)
                    except Exception:
                        continue

    def _get_hover_color(self, hex_color):
        """Simple utility to generate a slightly darker/different hover color."""
        # For our specific presets, we can hardcode them for best results
        hovers = {
            "#1f6aa5": "#144870", # Blue
            "#2ecc71": "#27ae60", # Emerald
            "#9b59b6": "#8e44ad", # Amethyst
            "#f1c40f": "#f39c12", # Gold
            "#ff007f": "#cc0066"  # Cyberpunk
        }
        return hovers.get(hex_color, "#2c3e50")

    def _get_transparent_hover(self, hex_color):
        """Generates a subtle transparent background hover color."""
        transparents = {
            "#1f6aa5": "#2a3f5f", # Light Blue
            "#2ecc71": "#2a4d3a", # Light Emerald
            "#9b59b6": "#3d2a4d", # Light Amethyst
            "#f1c40f": "#4d452a", # Light Gold
            "#ff007f": "#4d1a33"  # Light Cyberpunk
        }
        return transparents.get(hex_color, "#3b3b3b")

    def log(self, message, is_verbose=False):
        if not hasattr(self, "console_text"):
            return
        
        # Skip verbose logs if the setting is off
        if is_verbose and not self.app_settings.get("verbose_logging", False):
            return

        import re
        # Remove emojis for cleaner console output (matching common emoji unicode ranges)
        console_msg = re.sub(r'[\U00010000-\U0010ffff]', '', message)
        # Also remove some specific ones that might fall in other blocks
        for emj in ['⚠️', '✅', '🚀', '🔍', '📊', '📝', '✨', '💾', '📂', '📌', '🧩', '🗑']:
            console_msg = console_msg.replace(emj, '')
        console_msg = console_msg.strip()

        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.console_text.insert("end", f"[{timestamp}] {console_msg}\n")
        self.console_text.see("end")

        # Smart Status Logic
        color = "#2ecc71"  # Default green
        status_text = message

        if "⚠️" in message or "Error" in message:
            color = "#e74c3c"  # Red
        elif "🚀" in message or "RUNNING" in message or "Solving" in message:
            color = "#3498db"  # Blue
            status_text = "PROCESSING..."
        elif "✅" in message or "complete" in message.lower():
            status_text = "FINISHED"

        clean_msg = (
            status_text.replace("🔍", "")
            .replace("📊", "")
            .replace("🚀", "")
            .replace("✅", "")
            .replace("⚠️", "")
            .strip()
        )
        self.set_status(clean_msg, color)

    def set_status(self, text, color="#2ecc71"):
        if not hasattr(self, "status_label"):
            return
        self.status_label.configure(text=text.upper())
        self.status_dot.configure(text_color=color)

    def apply_cyberpunk_theme(self):
        """Applies a global neon aesthetic by overriding standard dark mode backgrounds."""
        cyber_bg = "#09090b"
        cyber_frame = "#120b1f"
        cyber_text = "#00f0ff"
        
        self.main_area.configure(fg_color=cyber_bg)
        self.sidebar_frame.configure(fg_color=cyber_frame, border_width=1, border_color="#00f0ff")
        if hasattr(self, "mini_sidebar"):
            self.mini_sidebar.configure(fg_color=cyber_frame, border_width=1, border_color="#00f0ff")
            
        self.console_frame.configure(fg_color="#000000", border_width=1, border_color="#ff003c")
        if hasattr(self, "console_text"):
            self.console_text.configure(fg_color="#000000", text_color="#00ff41")

        self.status_bar_frame.configure(fg_color=cyber_frame)
        self.status_label.configure(text_color=cyber_text)
        self.version_label.configure(text_color="#00ff41")
            
        self.bottom_row_frame.configure(fg_color=cyber_bg)
        self.main_container.configure(fg_color=cyber_frame)

        # Update Sidebar Nav
        current_frame = next((name for name, frame in self.frames.items() if frame.winfo_ismapped()), "home")
        self.select_frame(current_frame)
        
        # Update specific views if they exist
        if "home" in self.frames:
            v = self.frames["home"]
            if hasattr(v, "news_frame"):
                v.news_frame.configure(fg_color=cyber_frame)
            if hasattr(v, "carousel_frame"):
                v.carousel_frame.configure(fg_color=cyber_frame, border_color="#ff003c")
            for child in v.news_scroll.winfo_children():
                if isinstance(child, ctk.CTkFrame):
                    child.configure(fg_color=cyber_frame, border_color="#00f0ff")
                try:
                    top_bar = child.winfo_children()[0]
                    lbl_date = top_bar.winfo_children()[0]
                    lbl_date.configure(text_color="#00ff41")
                    lbl_title = child.winfo_children()[1]
                    lbl_title.configure(text_color=cyber_text)
                except Exception:
                    pass
        if "nlp" in self.frames:
            v = self.frames["nlp"]
            if hasattr(v, "left_panel"):
                v.left_panel.configure(fg_color=cyber_frame, border_width=1, border_color="#1a1a2e")
            if hasattr(v, "gen_output"):
                v.gen_output.configure(fg_color="#000000", text_color="#fcee0a", border_color="#ff003c", border_width=1)
            if hasattr(v, "results_text"):
                v.results_text.configure(fg_color="#000000", text_color="#00f0ff", border_color="#00ff41", border_width=1)
            if hasattr(v, "canvas_stats"):
                v.canvas_stats._apply_theme()
                v.canvas_stats.draw_nlp_stats([]) # Refresh
        if "llm" in self.frames:
            v = self.frames["llm"]
            if hasattr(v, "settings_frame"):
                v.settings_frame.configure(fg_color=cyber_frame, border_width=1, border_color="#1a1a2e")
            if hasattr(v, "chat_history"):
                v.chat_history.configure(fg_color="#000000", text_color=cyber_text, border_color="#ff003c", border_width=1)
            if hasattr(v, "message_entry"):
                v.message_entry.configure(fg_color="#000000", text_color="#00ff41", border_color="#00f0ff")
        if "search" in self.frames:
            v = self.frames["search"]
            if hasattr(v, "canvas"):
                v.canvas.configure(bg=cyber_bg)
            if hasattr(v, "settings_frame"):
                v.settings_frame.configure(fg_color=cyber_frame, border_width=1, border_color="#1a1a2e")
            v.draw_grid()
        if "tsp" in self.frames:
            v = self.frames["tsp"]
            v.canvas_route._apply_theme()
            v.canvas_conv._apply_theme()
            v.canvas_perf._apply_theme()
            v.canvas_complexity._apply_theme()
            v.canvas_bench._apply_theme()
            v.canvas_route.draw_tsp(v.cities)
            if hasattr(v, "settings_frame"):
                v.settings_frame.configure(fg_color=cyber_frame, border_width=1, border_color="#1a1a2e")
        if "settings" in self.frames:
            v = self.frames["settings"]
            for child in v.scroll.winfo_children():
                if isinstance(child, ctk.CTkFrame):
                    child.configure(fg_color=cyber_frame, border_width=1, border_color="#1a1a2e")
        if "about" in self.frames:
            v = self.frames["about"]
            v.team_name.configure(text_color=cyber_text)
            if hasattr(v, "info_card"):
                v.info_card.configure(fg_color=cyber_frame, border_color="#ff003c")
            if hasattr(v, "members_grid"):
                for card in v.members_grid.winfo_children():
                    card.configure(fg_color=cyber_frame, border_width=1, border_color="#00f0ff")
                    for child in card.winfo_children():
                        if isinstance(child, ctk.CTkLabel) and child.cget("text") != "":
                            child.configure(text_color=cyber_text)

        # Update all ControlBars if they exist
        for frame in self.frames.values():
            if hasattr(frame, "control_bar"):
                frame.control_bar.status_label.configure(text_color="#00ff41")
    
    def remove_cyberpunk_theme(self):
        """Restores the standard CustomTkinter theme background colors."""
        # Using default CTk transparent values allows the engine to handle Light/Dark normally
        self.main_area.configure(fg_color=("gray95", "gray10"))
        self.sidebar_frame.configure(fg_color=("gray90", "gray13"), border_width=0)
        if hasattr(self, "mini_sidebar"):
            self.mini_sidebar.configure(fg_color=("gray90", "gray13"), border_width=0)
        self.console_frame.configure(fg_color=("gray85", "gray17"), border_width=1, border_color=("gray80", "gray30"))
        if hasattr(self, "console_text"):
            self.console_text.configure(fg_color=("gray85", "gray17"), text_color=("black", "white"))

        self.status_bar_frame.configure(fg_color=SIDEBAR_COLOR)
        self.status_label.configure(text_color=("black", "white"))
        self.version_label.configure(text_color="gray")
            
        self.bottom_row_frame.configure(fg_color="transparent")
        self.main_container.configure(fg_color=("gray85", "gray17"))

        # Update Sidebar Nav
        current_frame = next((name for name, frame in self.frames.items() if frame.winfo_ismapped()), "home")
        self.select_frame(current_frame)
        
        if "home" in self.frames:
            v = self.frames["home"]
            if hasattr(v, "news_frame"):
                v.news_frame.configure(fg_color=("gray95", "gray12"))
            if hasattr(v, "carousel_frame"):
                v.carousel_frame.configure(fg_color=("gray95", "gray12"), border_color=("gray80", "gray20"))
            for child in v.news_scroll.winfo_children():
                if isinstance(child, ctk.CTkFrame):
                    child.configure(fg_color=("gray95", "gray14"), border_color=("gray85", "gray20"))
                try:
                    top_bar = child.winfo_children()[0]
                    lbl_date = top_bar.winfo_children()[0]
                    lbl_date.configure(text_color="gray")
                    lbl_title = child.winfo_children()[1]
                    lbl_title.configure(text_color=("black", "white"))
                except Exception:
                    pass
        if "nlp" in self.frames:
            v = self.frames["nlp"]
            if hasattr(v, "left_panel"):
                v.left_panel.configure(fg_color=("gray90", "gray13"), border_width=0)
            if hasattr(v, "gen_output"):
                v.gen_output.configure(fg_color=("gray85", "gray17"), text_color=("black", "white"), border_width=0)
            if hasattr(v, "results_text"):
                v.results_text.configure(fg_color=("gray85", "gray17"), text_color=("black", "white"), border_width=0)
            if hasattr(v, "canvas_stats"):
                v.canvas_stats._apply_theme()
        if "llm" in self.frames:
            v = self.frames["llm"]
            if hasattr(v, "settings_frame"):
                v.settings_frame.configure(fg_color=("gray90", "gray13"), border_width=0)
            if hasattr(v, "chat_history"):
                v.chat_history.configure(fg_color=("gray85", "gray17"), text_color=("black", "white"), border_width=0)
            if hasattr(v, "message_entry"):
                v.message_entry.configure(fg_color=("white", "gray20"), text_color=("black", "white"), border_color=("gray80", "gray30"))
        if "search" in self.frames:
            v = self.frames["search"]
            if hasattr(v, "canvas"):
                v.canvas.configure(bg="#2b2b2b")
            if hasattr(v, "settings_frame"):
                v.settings_frame.configure(fg_color=("gray90", "gray13"), border_width=0)
            v.draw_grid()
        if "tsp" in self.frames:
            v = self.frames["tsp"]
            v.canvas_route._apply_theme()
            v.canvas_conv._apply_theme()
            v.canvas_perf._apply_theme()
            v.canvas_complexity._apply_theme()
            v.canvas_bench._apply_theme()
            v.canvas_route.draw_tsp(v.cities)
            if hasattr(v, "settings_frame"):
                v.settings_frame.configure(fg_color=("gray90", "gray13"), border_width=0)
        
        if "settings" in self.frames:
            v = self.frames["settings"]
            for child in v.scroll.winfo_children():
                if isinstance(child, ctk.CTkFrame):
                    child.configure(fg_color=("gray90", "gray13"), border_width=0)
            
        if "about" in self.frames:
            v = self.frames["about"]
            v.team_name.configure(text_color=("black", "white"))
            if hasattr(v, "info_card"):
                v.info_card.configure(fg_color=("gray90", "gray13"), border_color=("gray80", "gray20"))
            new_color = self.app_settings.get("accent_color", ACCENT_COLOR)
            hover_color = self._get_hover_color(new_color)
            transparent_hover = self._get_transparent_hover(new_color)
            v.license_badge.configure(fg_color=new_color, hover_color=hover_color)
            if hasattr(v, "members_grid"):
                for card in v.members_grid.winfo_children():
                    card.configure(fg_color=("gray90", "gray13"), border_width=0)
                    try:
                        for child in card.winfo_children():
                            if isinstance(child, ctk.CTkLabel) and child.cget("text") != "":
                                child.configure(text_color=("black", "white"))
                        
                        btn_frame = card.winfo_children()[-1]
                        for btn in btn_frame.winfo_children():
                            if isinstance(btn, ctk.CTkButton):
                                btn.configure(border_color=new_color, hover_color=transparent_hover)
                    except Exception:
                        continue

        # Revert all ControlBars if they exist
        for frame in self.frames.values():
            if hasattr(frame, "control_bar"):
                frame.control_bar.status_label.configure(text_color=("black", "white"))

    def play_completion_sound(self):
        if self.app_settings.get("completion_sound", True):
            try:
                # Cross-platform way to trigger a system beep
                self.bell()
            except Exception:
                pass

    def on_closing(self):
        """Dedicated handler to ensure all threads stop and app closes completely."""
        self.log("System shutting down...")
        
        # Save settings
        SettingsManager.save(self.app_settings)

        # Stop background worker in TSP if it exists and is running
        if (
            "tsp" in self.frames
            and hasattr(self.frames["tsp"], "worker")
            and self.frames["tsp"].worker
        ):
            self.frames["tsp"].worker.stop()

        self.quit()
        self.destroy()
