import customtkinter as ctk

class SettingsView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        
        self.app = self.master.master.master
        settings = self.app.app_settings

        # Get dynamic hover
        hover_color = self.app._get_hover_color(settings["accent_color"])

        # Main Scrollable Area
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True, padx=20, pady=10)

        ctk.CTkLabel(self.scroll, text="Global Settings", font=ctk.CTkFont(size=24, weight="bold")).pack(pady=20)
        
        # --- UI Appearance Section ---
        ctk.CTkLabel(self.scroll, text="Aesthetics & Theme", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(20, 10))

        # Theme Setting
        self.theme_frame = ctk.CTkFrame(self.scroll)
        self.theme_frame.pack(pady=5, padx=40, fill="x")
        ctk.CTkLabel(self.theme_frame, text="Appearance Mode:").pack(side="left", padx=20, pady=10)
        self.theme_option = ctk.CTkOptionMenu(self.theme_frame, values=["Dark", "Light", "System", "Cyberpunk"], 
                                               command=self.change_appearance_mode,
                                               button_color=settings["accent_color"], button_hover_color=hover_color, dropdown_hover_color=hover_color)
        self.theme_option.pack(side="right", padx=20, pady=10)
        self.theme_option.set(settings["appearance_mode"])

        # Scaling Setting
        self.scaling_frame = ctk.CTkFrame(self.scroll)
        self.scaling_frame.pack(pady=5, padx=40, fill="x")
        ctk.CTkLabel(self.scaling_frame, text="UI Scaling:").pack(side="left", padx=20, pady=10)
        self.scaling_option = ctk.CTkOptionMenu(self.scaling_frame, values=["80%", "90%", "100%", "110%", "120%"],
                                                 command=self.change_scaling,
                                                 button_color=settings["accent_color"], button_hover_color=hover_color, dropdown_hover_color=hover_color)
        self.scaling_option.pack(side="right", padx=20, pady=10)
        self.scaling_option.set(settings["ui_scaling"])

        # Accent Color Setting
        self.accent_frame = ctk.CTkFrame(self.scroll)
        self.accent_frame.pack(pady=5, padx=40, fill="x")
        ctk.CTkLabel(self.accent_frame, text="Accent Color:").pack(side="left", padx=20, pady=10)

        self.accent_option = ctk.CTkOptionMenu(
            self.accent_frame, 
            values=["Blue (Default)", "Emerald", "Amethyst", "Gold", "Cyberpunk"],
            command=self.change_accent_color,
            button_color=settings["accent_color"], button_hover_color=hover_color, dropdown_hover_color=hover_color
        )

        self.accent_option.pack(side="right", padx=20, pady=10)
        current_accent = [k for k, v in {"Blue (Default)": "#1f6aa5", "Emerald": "#2ecc71", "Amethyst": "#9b59b6", "Gold": "#f1c40f", "Cyberpunk": "#ff007f"}.items() if v == settings["accent_color"]]
        if current_accent: self.accent_option.set(current_accent[0])

        # --- Visualization Section ---
        ctk.CTkLabel(self.scroll, text="Graph Visualization Controls", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(30, 10))

        # Node Size
        self.node_frame = ctk.CTkFrame(self.scroll)
        self.node_frame.pack(pady=5, padx=40, fill="x")
        ctk.CTkLabel(self.node_frame, text="Node Size:").pack(side="left", padx=20, pady=10)
        self.node_slider = ctk.CTkSlider(self.node_frame, from_=50, to=500, command=self.update_node_size,
                                         button_color=settings["accent_color"], button_hover_color=hover_color)
        self.node_slider.pack(side="right", padx=20, pady=10)
        self.node_slider.set(settings["node_size"])

        # Edge Width
        self.edge_frame = ctk.CTkFrame(self.scroll)
        self.edge_frame.pack(pady=5, padx=40, fill="x")
        ctk.CTkLabel(self.edge_frame, text="Path Thickness:").pack(side="left", padx=20, pady=10)
        self.edge_slider = ctk.CTkSlider(self.edge_frame, from_=1, to=10, command=self.update_edge_width,
                                         button_color=settings["accent_color"], button_hover_color=hover_color)
        self.edge_slider.pack(side="right", padx=20, pady=10)
        self.edge_slider.set(settings["edge_width"])

        # --- Performance & Features ---
        ctk.CTkLabel(self.scroll, text="Performance & Logic", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(30, 10))

        self.switches_frame = ctk.CTkFrame(self.scroll)
        self.switches_frame.pack(pady=10, padx=40, fill="x")

        self.perf_switch = ctk.CTkSwitch(self.switches_frame, text="Performance Mode (Disable real-time viz)", 
                                        command=self.toggle_performance,
                                        progress_color=settings["accent_color"], button_hover_color=hover_color)
        self.perf_switch.pack(pady=10, padx=20, anchor="w")
        if settings["performance_mode"]: self.perf_switch.select()

        self.news_switch = ctk.CTkSwitch(self.switches_frame, text="Enable Live AI Science Feed", 
                                        command=self.toggle_news_feed,
                                        progress_color=settings["accent_color"], button_hover_color=hover_color)
        self.news_switch.pack(pady=10, padx=20, anchor="w")
        if settings["news_enabled"]: self.news_switch.select()

        self.verbose_switch = ctk.CTkSwitch(self.switches_frame, text="Verbose Logging", 
                                           command=self.toggle_logging,
                                           progress_color=settings["accent_color"], button_hover_color=hover_color)
        self.verbose_switch.pack(pady=10, padx=20, anchor="w")
        if settings["verbose_logging"]: self.verbose_switch.select()

        self.sound_switch = ctk.CTkSwitch(self.switches_frame, text="Algorithm Completion Alerts (Beep)", 
                                         command=self.toggle_sound,
                                         progress_color=settings["accent_color"], button_hover_color=hover_color)
        self.sound_switch.pack(pady=10, padx=20, anchor="w")
        if settings["completion_sound"]: self.sound_switch.select()

        # Language
        self.lang_frame = ctk.CTkFrame(self.scroll)
        self.lang_frame.pack(pady=5, padx=40, fill="x")
        ctk.CTkLabel(self.lang_frame, text="Application Language:").pack(side="left", padx=20, pady=10)
        self.lang_option = ctk.CTkOptionMenu(self.lang_frame, values=["English", "Română"], 
                                            command=self.change_language,
                                            button_color=settings["accent_color"], button_hover_color=hover_color, dropdown_hover_color=hover_color)
        self.lang_option.pack(side="right", padx=20, pady=10)
        self.lang_option.set(settings["language"])

    def change_appearance_mode(self, new_appearance_mode: str):
        self.app.app_settings["appearance_mode"] = new_appearance_mode
        if new_appearance_mode == "Cyberpunk":
            ctk.set_appearance_mode("Dark")
            self.app.apply_cyberpunk_theme()
        else:
            ctk.set_appearance_mode(new_appearance_mode)
            self.app.remove_cyberpunk_theme()

    def change_scaling(self, new_scaling: str):
        self.app.app_settings["ui_scaling"] = new_scaling
        new_scaling_float = int(new_scaling.replace("%", "")) / 100
        ctk.set_widget_scaling(new_scaling_float)

    def change_accent_color(self, color_name: str):
        colors = {"Blue (Default)": "#1f6aa5", "Emerald": "#2ecc71", "Amethyst": "#9b59b6", "Gold": "#f1c40f", "Cyberpunk": "#ff007f"}
        hex_code = colors.get(color_name, "#1f6aa5")
        self.app.app_settings["accent_color"] = hex_code
        self.app.apply_accent_color()
        self.app.log(f"Accent color updated to {color_name}")

    def update_node_size(self, value):
        self.app.app_settings["node_size"] = int(value)
        self.app.log(f"Node Size set to: {int(value)}", is_verbose=True)

    def update_edge_width(self, value):
        self.app.app_settings["edge_width"] = int(value)
        self.app.log(f"Edge Width set to: {int(value)}", is_verbose=True)

    def toggle_performance(self):
        self.app.app_settings["performance_mode"] = self.perf_switch.get()
        self.app.log(f"Performance Mode: {'ON' if self.perf_switch.get() else 'OFF'}")

    def toggle_news_feed(self):
        enabled = self.news_switch.get()
        self.app.app_settings["news_enabled"] = enabled
        home_view = self.app.frames.get("home")
        if home_view:
            if not enabled:
                home_view.news_frame.grid_forget()
                home_view.container.grid_columnconfigure(1, weight=0)
            else:
                home_view.container.grid_columnconfigure(1, weight=2)
                home_view.news_frame.grid(row=0, column=1, sticky="nsew", padx=(15, 0))

    def toggle_logging(self):
        self.app.app_settings["verbose_logging"] = self.verbose_switch.get()
        self.app.log(f"Verbose logging: {'Enabled' if self.verbose_switch.get() else 'Disabled'}")

    def toggle_sound(self):
        self.app.app_settings["completion_sound"] = self.sound_switch.get()
        self.app.log(f"Alert sounds: {'Enabled' if self.sound_switch.get() else 'Disabled'}")

    def change_language(self, lang):
        self.app.app_settings["language"] = lang
        self.app.log(f"Language changed to: {lang} (Requires restart)")
