import os

import customtkinter as ctk
from PIL import Image

from src.components.tutorial import TutorialWindow
from src.utils.config import ACCENT_COLOR


class HomeView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        self.tutorial_shown = False

        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True, padx=40, pady=40)
        self.container.grid_columnconfigure(0, weight=5)
        self.container.grid_columnconfigure(1, weight=2)
        self.container.grid_rowconfigure(0, weight=1)

        # Elegant Carousel Frame (Left)
        self.carousel_frame = ctk.CTkFrame(
            self.container,
            corner_radius=25,
            border_width=1,
            border_color=("gray80", "gray20"),
            fg_color=("gray95", "gray12"),
        )
        self.carousel_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 15))

        # Slide Content Area (Middle)
        self.slide_content = ctk.CTkFrame(self.carousel_frame, fg_color="transparent")
        self.slide_content.place(relx=0.5, rely=0.4, anchor="center")

        self.slide_image_label = ctk.CTkLabel(self.slide_content, text="")
        self.slide_image_label.pack(pady=(0, 20))

        self.slide_icon = ctk.CTkLabel(
            self.slide_content, text="", font=ctk.CTkFont(size=60)
        )
        self.slide_icon.pack()

        self.slide_title = ctk.CTkLabel(
            self.slide_content, text="", font=ctk.CTkFont(size=26, weight="bold")
        )
        self.slide_title.pack(pady=15)

        self.slide_desc = ctk.CTkLabel(
            self.slide_content,
            text="",
            font=ctk.CTkFont(size=16),
            text_color="gray",
            wraplength=600,
            justify="center",
        )
        self.slide_desc.pack(pady=5)

        # Indicator Frame (Bottom section)
        self.bottom_ui_frame = ctk.CTkFrame(self.carousel_frame, fg_color="transparent")
        self.bottom_ui_frame.pack(side="bottom", fill="x", pady=20)

        # 1. Carousel Indicators (Dots)
        self.indicators_frame = ctk.CTkFrame(
            self.bottom_ui_frame, fg_color="transparent"
        )
        self.indicators_frame.pack(pady=(0, 15))

        # 2. Action Buttons (Get Started, Meet the Team)
        self.action_frame = ctk.CTkFrame(self.bottom_ui_frame, fg_color="transparent")
        self.action_frame.pack(pady=(5, 10))

        app = self.master.master.master
        current_accent = app.app_settings.get("accent_color", ACCENT_COLOR)
        hover_color = app._get_hover_color(current_accent)

        self.start_btn = ctk.CTkButton(
            self.action_frame,
            text="🚀 GET STARTED",
            font=ctk.CTkFont(weight="bold"),
            command=self.handle_get_started,
            width=180,
            height=45,
            corner_radius=10,
            fg_color=current_accent,
            hover_color=hover_color,
        )
        self.start_btn.pack(side="left", padx=10)

        self.about_btn = ctk.CTkButton(
            self.action_frame,
            text="👥 MEET THE TEAM",
            font=ctk.CTkFont(weight="bold"),
            command=lambda: self.master.master.master.select_frame("about"),
            width=180,
            height=45,
            corner_radius=10,
            fg_color="transparent",
            border_width=1,
        )
        self.about_btn.pack(side="left", padx=10)

        # News Feed Frame (Right)
        self.news_visible = True
        self.news_frame = ctk.CTkFrame(
            self.container,
            corner_radius=25,
            border_width=0,
            fg_color=("gray95", "gray12"),
        )
        self.news_frame.grid(row=0, column=1, sticky="nsew", padx=(15, 0))

        self.news_header = ctk.CTkFrame(self.news_frame, fg_color="transparent")
        self.news_header.pack(fill="x", padx=20, pady=20)

        self.collapse_news_btn = ctk.CTkButton(
            self.news_header,
            text="◂ Collapse",
            width=60,
            height=25,
            fg_color="transparent",
            hover_color=("gray85", "gray25"),
            text_color="gray",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self.toggle_news,
        )
        self.collapse_news_btn.pack(side="right", padx=(10, 0))

        ctk.CTkLabel(
            self.news_header,
            text="LIVE",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#e74c3c",
        ).pack(side="right", padx=5)
        ctk.CTkLabel(
            self.news_header,
            text="🔬 AI Science",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).pack(side="left")

        # Search Bar for News
        self.search_frame = ctk.CTkFrame(self.news_frame, fg_color="transparent")
        self.search_frame.pack(fill="x", padx=20, pady=(0, 10))

        self.news_search_entry = ctk.CTkEntry(
            self.search_frame,
            placeholder_text="Search AI research...",
            height=30,
            corner_radius=10,
            border_width=1,
        )
        self.news_search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.news_search_entry.bind(
            "<Return>", lambda e: self.populate_news(self.news_search_entry.get())
        )

        self.search_btn = ctk.CTkButton(
            self.search_frame,
            text="🔍",
            width=30,
            height=30,
            corner_radius=10,
            fg_color=current_accent,
            hover_color=hover_color,
            command=lambda: self.populate_news(self.news_search_entry.get()),
        )
        self.search_btn.pack(side="right")

        self.news_scroll = ctk.CTkScrollableFrame(
            self.news_frame, fg_color="transparent"
        )
        self.news_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 20))

        self.populate_news()

        # Show News button (hidden by default) - Elegant FAB
        self.show_news_btn = ctk.CTkButton(
            self.container,
            text="📰",
            font=ctk.CTkFont(size=14),
            command=self.toggle_news,
            width=28,
            height=28,
            corner_radius=14,
            bg_color=("gray95", "gray12"),
            fg_color=("gray95", "gray12"),
            text_color=("gray10", "gray90"),
            hover_color=("gray80", "gray20"),
        )

        # Slide Data
        self.slides = [
            {
                "icon": "🛣",
                "title": "TSP Visualizer",
                "desc": "Explore pathfinding algorithms like Genetic Algorithm and Simulated Annealing in real-time.",
                "image": "assets/slide1.png",
            },
            {
                "icon": "🔤",
                "title": "NLP Workbench",
                "desc": "Process complex text with advanced tokenization, Markov generation, and sentiment analysis.",
                "image": "assets/slide2.png",
            },
            {
                "icon": "📊",
                "title": "Rigorous Benchmarking",
                "desc": "Compare execution times, convergence rates, and solution quality across different problem sizes.",
                "image": "assets/slide3.png",
            },
            {
                "icon": "⚡",
                "title": "Fluid Workspace",
                "desc": "Enjoy a distraction-free environment with real-time logs and a smart status bar.",
                "image": "assets/slide4.png",
            },
        ]

        self.indicator_buttons = []
        for i in range(len(self.slides)):
            btn = ctk.CTkButton(
                self.indicators_frame,
                text="○",
                width=25,
                height=25,
                fg_color="transparent",
                text_color="gray",
                hover_color=("gray85", "gray25"),
                font=ctk.CTkFont(size=20),
                command=lambda idx=i: self.select_slide(idx),
            )
            btn.pack(side="left", padx=2)
            self.indicator_buttons.append(btn)

        self.current_slide = 0
        self.auto_scroll_id = None
        self.update_slide()
        self.start_auto_scroll()

    def toggle_news(self):
        if self.news_visible:
            self.news_frame.grid_forget()
            # Collapse the column weight to 0 so the carousel expands
            self.container.grid_columnconfigure(1, weight=0, minsize=0)
            self.show_news_btn.place(relx=1.0, rely=0.0, anchor="ne", x=-30, y=5)
            self.news_visible = False
        else:
            self.show_news_btn.place_forget()
            # Restore the column weight
            self.container.grid_columnconfigure(1, weight=2, minsize=200)
            self.news_frame.grid(row=0, column=1, sticky="nsew", padx=(15, 0))
            self.news_visible = True

    def handle_get_started(self):
        def navigate_and_tutorial():
            app = self.master.master.master
            app.select_frame("tsp")
            # Trigger TSP tutorial specifically
            if "tsp" in app.frames:
                self.after(200, app.frames["tsp"].show_tutorial)

        if not self.tutorial_shown:
            self.tutorial_shown = True
            steps = [
                {
                    "icon": "👋",
                    "title": "Welcome to JderuAI!",
                    "text": "This application brings Artificial Intelligence algorithms to life. In this quick tour, you'll learn how to navigate the workspace efficiently.",
                },
                {
                    "icon": "⚙️",
                    "title": "Configure Algorithms",
                    "text": "In tabs like TSP or Search, use the left sidebar to tweak parameters like Population Size, Mutation Rate, or Cooling Schedule before running your simulation.",
                },
                {
                    "icon": "📊",
                    "title": "Interactive Visuals",
                    "text": "Switch between visualizations using the inner tabs. Watch algorithms converge in real-time or compare them in the rigorous Benchmarking section.",
                },
                {
                    "icon": "🚀",
                    "title": "You're Ready!",
                    "text": "Click 'Finish' to jump straight into the TSP visualizer and start exploring. Happy coding!",
                },
            ]
            TutorialWindow(
                self,
                steps=steps,
                title="Welcome to JderuAI",
                on_complete=navigate_and_tutorial,
            )
        else:
            navigate_and_tutorial()

    def select_slide(self, index):
        self.current_slide = index
        self.update_slide()
        if self.auto_scroll_id:
            self.after_cancel(self.auto_scroll_id)
        self.start_auto_scroll()

    def start_auto_scroll(self):
        self.auto_scroll_id = self.after(6000, self.next_slide)

    def next_slide(self):
        self.current_slide = (self.current_slide + 1) % len(self.slides)
        self.update_slide()
        self.start_auto_scroll()

    def update_slide(self):
        slide = self.slides[self.current_slide]
        app = self.master.master.master
        current_accent = app.app_settings.get("accent_color", ACCENT_COLOR)

        image_loaded = False
        if os.path.exists(slide["image"]):
            try:
                pil_img = Image.open(slide["image"])
                pil_img.thumbnail((700, 350))
                ctk_img = ctk.CTkImage(
                    light_image=pil_img, dark_image=pil_img, size=pil_img.size
                )
                self.slide_image_label.configure(image=ctk_img)
                self.slide_image_label.pack(pady=(0, 20), before=self.slide_title)
                self.slide_icon.pack_forget()
                image_loaded = True
            except Exception:
                pass

        if not image_loaded:
            self.slide_image_label.pack_forget()
            self.slide_icon.configure(text=slide["icon"])
            self.slide_icon.pack(before=self.slide_title)

        self.slide_title.configure(text=slide["title"])
        self.slide_desc.configure(text=slide["desc"])

        for i, btn in enumerate(self.indicator_buttons):
            if i == self.current_slide:
                btn.configure(text="●", text_color=current_accent)
            else:
                btn.configure(text="○", text_color="gray")

    def populate_news(self, query=None):
        # Clear existing news items
        for child in self.news_scroll.winfo_children():
            child.destroy()

        # Initial loading message
        self.loading_lbl = ctk.CTkLabel(
            self.news_scroll,
            text="Fetching live AI news..."
            if not query
            else f"Searching AI news for: {query}...",
            font=ctk.CTkFont(slant="italic"),
            text_color="gray",
        )
        self.loading_lbl.pack(pady=20)

        import threading

        def fetch_news():
            try:
                import urllib.request
                import urllib.parse
                import xml.etree.ElementTree as ET

                # Reliable Scientific Sources Only
                # We target reputable journals and research platforms
                scientific_domains = "site:sciencedaily.com OR site:nature.com OR site:phys.org OR site:arxiv.org OR site:mit.edu OR site:science.org OR site:technologyreview.com"

                base_query = "(Artificial Intelligence OR Machine Learning OR Neural Networks) (research OR science OR paper OR study)"
                if query:
                    search_term = f"({query}) {base_query} {scientific_domains}"
                else:
                    search_term = f"{base_query} {scientific_domains}"

                encoded_query = urllib.parse.quote(search_term)
                url = f"https://news.google.com/rss/search?q={encoded_query}&hl=en-US&gl=US&ceid=US:en"

                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req) as response:
                    data = response.read()

                root = ET.fromstring(data)
                news_items = []
                for item in root.findall(".//item")[:15]:  # Get latest 15 items
                    title = item.find("title").text
                    link = item.find("link").text
                    pub_date = item.find("pubDate").text
                    # Simple date cleaning
                    clean_date = (
                        " ".join(pub_date.split()[:4]) if pub_date else "Recent"
                    )

                    # Ensure we have a valid title split
                    title_parts = title.split(" - ")
                    main_title = title_parts[0]
                    source = (
                        title_parts[-1]
                        if len(title_parts) > 1
                        else "Scientific Journal"
                    )

                    # Add a prefix icon for science
                    news_items.append(
                        {
                            "date": clean_date,
                            "title": main_title,
                            "tag": source.upper(),
                            "desc": f"Academic source: {source}",
                            "url": link,
                        }
                    )

                if not news_items:
                    self.after(
                        0,
                        lambda: self.loading_lbl.configure(
                            text="No scientific AI research found for this search."
                        ),
                    )
                else:
                    self.after(0, lambda: self.display_news(news_items))
            except Exception as e:
                err_msg = str(e)
                self.after(
                    0,
                    lambda msg=err_msg: self.loading_lbl.configure(
                        text=f"Failed to load news: {msg}"
                    ),
                )

        threading.Thread(target=fetch_news, daemon=True).start()

    def display_news(self, news_items):
        self.loading_lbl.pack_forget()
        import webbrowser

        app = self.master.master.master
        mode = app.app_settings.get("appearance_mode", "Dark")
        is_cyber = mode == "Cyberpunk"

        card_fg = "#120b1f" if is_cyber else ("gray95", "gray14")
        card_border = "#00f0ff" if is_cyber else ("gray85", "gray20")

        for item in news_items:
            card = ctk.CTkFrame(
                self.news_scroll,
                corner_radius=10,
                border_width=1,
                border_color=card_border,
                fg_color=card_fg,
                cursor="hand2",
            )
            card.pack(fill="x", pady=8, padx=5)

            top_bar = ctk.CTkFrame(card, fg_color="transparent")
            top_bar.pack(fill="x", padx=15, pady=(10, 5))

            lbl_date = ctk.CTkLabel(
                top_bar,
                text=item["date"],
                font=ctk.CTkFont(size=10, slant="italic"),
                text_color="#00ff41" if is_cyber else "gray",
            )
            lbl_date.pack(side="left")
            lbl_tag = ctk.CTkLabel(
                top_bar,
                text=item["tag"],
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color=self.master.master.master.app_settings.get("accent_color", ACCENT_COLOR),
            )
            lbl_tag.pack(side="right")

            lbl_title = ctk.CTkLabel(
                card,
                text=item["title"],
                font=ctk.CTkFont(size=14, weight="bold"),
                anchor="w",
                wraplength=200,
                justify="left",
            )
            lbl_title.pack(fill="x", padx=15, pady=2)
            lbl_desc = ctk.CTkLabel(
                card,
                text=item["desc"],
                font=ctk.CTkFont(size=11, slant="italic"),
                text_color="gray",
                anchor="w",
            )
            lbl_desc.pack(fill="x", padx=15, pady=(0, 15))

            def open_link(e, url=item["url"]):
                webbrowser.open(url)

            def on_enter(e, c=card):
                c.configure(fg_color=("gray90", "gray18"))

            def on_leave(e, c=card):
                c.configure(fg_color=("gray95", "gray14"))

            for widget in [card, top_bar, lbl_date, lbl_tag, lbl_title, lbl_desc]:
                widget.bind("<Button-1>", open_link)
                widget.bind("<Enter>", on_enter)
                widget.bind("<Leave>", on_leave)
