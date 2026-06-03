import customtkinter as ctk
from src.algorithms.nlp.tokenizer import Tokenizer
from src.algorithms.nlp.markov import MarkovChain
from src.components.graph_canvas import GraphCanvas

from src.utils.config import ACCENT_COLOR
from src.algorithms.nlp.extra_tools import NLPExtraTools
from tkinter import filedialog

class NLPView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        
        app = self.master.master.master
        current_accent = app.app_settings.get("accent_color", ACCENT_COLOR)
        hover_color = app._get_hover_color(current_accent)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Header
        self.header = ctk.CTkFrame(self, height=40, fg_color="transparent")
        self.header.grid(row=0, column=0, sticky="ew", pady=10)
        
        ctk.CTkLabel(self.header, text="NLP INTELLIGENCE WORKBENCH", font=ctk.CTkFont(size=18, weight="bold")).pack(side="left", padx=20)
        
        self.import_btn = ctk.CTkButton(self.header, text="📂 LOAD FILE", width=120, command=self.load_text_file,
                                       fg_color="transparent", border_width=1, border_color=current_accent)
        self.import_btn.pack(side="right", padx=10)

        self.export_btn = ctk.CTkButton(self.header, text="💾 EXPORT REPORT", width=120, command=self.export_analysis,
                                       fg_color="transparent", border_width=1, border_color=current_accent)
        self.export_btn.pack(side="right", padx=20)
        
        # Main Layout
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(1, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)
        
        # Left side: Input & Analysis Control
        self.left_panel = ctk.CTkFrame(self.content_frame)
        self.left_panel.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        ctk.CTkLabel(self.left_panel, text="INPUT SOURCE", font=ctk.CTkFont(weight="bold")).pack(pady=10)
        self.text_input = ctk.CTkTextbox(self.left_panel, height=250, border_width=1)
        self.text_input.pack(fill="both", expand=True, padx=15, pady=5)
        
        self.btn_grid = ctk.CTkFrame(self.left_panel, fg_color="transparent")
        self.btn_grid.pack(fill="x", pady=10)
        
        self.analyze_btn = ctk.CTkButton(self.btn_grid, text="🔍 FULL ANALYSIS", command=self.run_analysis, 
                                        fg_color=current_accent, hover_color=hover_color)
        self.analyze_btn.pack(side="left", padx=10, expand=True)
        
        self.summarize_btn = ctk.CTkButton(self.btn_grid, text="📝 SUMMARIZE", command=self.run_summarization,
                                          fg_color="transparent", border_width=1, border_color=current_accent)
        self.summarize_btn.pack(side="left", padx=10, expand=True)

        self.tutorial_btn = ctk.CTkButton(self.left_panel, text="💡 HOW TO USE", command=self.show_tutorial, 
                                         fg_color="#2ecc71", hover_color="#27ae60")
        self.tutorial_btn.pack(pady=(0, 15), padx=15, fill="x")
        
        self.results_text = ctk.CTkTextbox(self.left_panel, height=200, font=ctk.CTkFont(family="monospace", size=12))
        self.results_text.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        # Right side: Visuals & Generation
        self.right_panel = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.right_panel.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        
        self.viz_tabs = ctk.CTkTabview(self.right_panel, segmented_button_selected_color=current_accent)
        self.viz_tabs.pack(fill="both", expand=True)
        self.viz_tabs.add("Visual Stats")
        self.viz_tabs.add("Sentiment")
        self.viz_tabs.add("Markov Gen")
        
        self.canvas_stats = GraphCanvas(self.viz_tabs.tab("Visual Stats"))
        self.canvas_stats.pack(fill="both", expand=True)
        
        # Sentiment View
        self.sent_frame = ctk.CTkFrame(self.viz_tabs.tab("Sentiment"), fg_color="transparent")
        self.sent_frame.pack(fill="both", expand=True)
        self.sent_label = ctk.CTkLabel(self.sent_frame, text="Run analysis to see sentiment", font=ctk.CTkFont(size=20))
        self.sent_label.pack(expand=True)
        
        # Markov View
        self.markov_container = ctk.CTkFrame(self.viz_tabs.tab("Markov Gen"), fg_color="transparent")
        self.markov_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.train_btn = ctk.CTkButton(self.markov_container, text="🧠 TRAIN MODEL", command=self.train_markov,
                                      fg_color=current_accent, hover_color=hover_color)
        self.train_btn.pack(pady=10)
        
        ctk.CTkLabel(self.markov_container, text="Generation Length (tokens):").pack()
        self.gen_len_slider = ctk.CTkSlider(self.markov_container, from_=10, to=500, number_of_steps=49)
        self.gen_len_slider.pack(pady=5)
        self.gen_len_slider.set(50)
        
        self.generate_btn = ctk.CTkButton(self.markov_container, text="✨ GENERATE", command=self.generate_text,
                                         fg_color=current_accent, hover_color=hover_color)
        self.generate_btn.pack(pady=10)
        
        self.gen_output = ctk.CTkTextbox(self.markov_container, height=250)
        self.gen_output.pack(fill="both", expand=True, pady=10)
        
        # State
        self.extra_tools = NLPExtraTools()
        
        # Merge built-in dictionaries with dynamically loaded ones
        combined_dicts = {
            "Technical": {"ai", "algorithm", "data", "model", "code", "python", "neural", "logic", "tensor", "compute", "training", "weights"},
            "Literary": {"love", "heart", "soul", "nature", "beauty", "dream", "life", "star", "night", "moon", "grace", "hope"},
        }
        # Add sentiment lexicons as distinct dictionaries
        for lang, lexicon in self.extra_tools.lexicons.items():
            for key, words in lexicon.items():
                combined_dicts[f"{lang.upper()} {key.capitalize()}"] = set(words)

        self.tokenizer = Tokenizer(dictionaries=combined_dicts)
        self.markov = MarkovChain()

    def load_text_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("Text files", "*.txt")])
        if file_path:
            with open(file_path, 'r', encoding='utf-8') as f:
                self.text_input.delete("1.0", "end")
                self.text_input.insert("1.0", f.read())
                self.master.master.master.log(f"Loaded text from {file_path}")

    def run_summarization(self):
        text = self.text_input.get("1.0", "end-1c")
        if not text.strip(): 
            self.master.master.master.log("⚠️ Please enter some text to summarize!")
            return
            
        def task():
            summary = self.extra_tools.summarize(text)
            self.after(0, lambda: update_ui(summary))
            
        def update_ui(summary):
            self.results_text.delete("1.0", "end")
            self.results_text.insert("end", "📌 EXTRACTIVE SUMMARY\n", "header")
            self.results_text.insert("end", f"{'-'*30}\n")
            self.results_text.insert("end", summary)
            self.master.master.master.log("Text summarized successfully.")
            
        import threading
        threading.Thread(target=task, daemon=True).start()

    def run_analysis(self):
        text = self.text_input.get("1.0", "end-1c")
        if not text: return
        
        def task():
            # Tokenizer & Stats
            self.tokenizer.tokenize(text, remove_stopwords=True)
            analysis = self.tokenizer.analyze()
            
            # Sentiment
            sentiment, pos, neg = self.extra_tools.analyze_sentiment(text)
            self.after(0, lambda: update_ui(analysis, sentiment, pos, neg))
            
        def update_ui(analysis, sentiment, pos, neg):
            sent_color = "#2ecc71" if sentiment == "Pozitiv" else "#e74c3c" if sentiment == "Negativ" else "gray"
            self.sent_label.configure(text=f"SENTIMENT: {sentiment.upper()}", text_color=sent_color)
            
            # Output
            self.results_text.delete("1.0", "end")
            self.results_text.insert("end", "📊 ANALYSIS REPORT\n", "header")
            self.results_text.insert("end", f"{'='*30}\n")
            self.results_text.insert("end", f"Sentiment:    {sentiment}\n")
            self.results_text.insert("end", f"Pos/Neg words: {pos}/{neg}\n")
            self.results_text.insert("end", f"Total Tokens:  {analysis['total_tokens']}\n")
            self.results_text.insert("end", "\nDictionary Stats:\n")
            for d, stats in analysis['dictionary_stats'].items():
                self.results_text.insert("end", f"• {d:10}: {stats['count']} ({stats['percentage']:.1f}%)\n")
            
            self.canvas_stats.draw_nlp_stats(analysis['most_common'])
            self.viz_tabs.set("Visual Stats")
            app = self.master.master.master
            app.log(f"Deep analysis completed. Detected sentiment: {sentiment}")
            app.play_completion_sound()
            
        import threading
        threading.Thread(target=task, daemon=True).start()

    def train_markov(self):
        text = self.text_input.get("1.0", "end-1c")
        if not text or len(text.strip()) < 10:
            self.master.master.master.log("⚠️ Input text too short for training.")
            return
        self.markov.train(text)
        self.master.master.master.log("✅ Markov chain trained on current input.")

    def generate_text(self):
        length = int(self.gen_len_slider.get())
        self.master.master.master.log(f"✨ Generating {length} tokens...")
        generated = self.markov.generate(length=length)
        
        self.gen_output.delete("1.0", "end")
        self.viz_tabs.set("Markov Gen")
        
        if hasattr(self, '_type_job') and self._type_job:
            self.after_cancel(self._type_job)
        
        # Typewriter effect
        words = generated.split()
        def type_word(index):
            if index < len(words):
                word = words[index]
                self.gen_output.insert("end", word + " ")
                self.gen_output.see("end")
                app = self.master.master.master
                app.log(f"📝 Generated token [{index+1}/{len(words)}]: '{word}'", is_verbose=True)
                self._type_job = self.after(30, lambda: type_word(index + 1))
            else:
                app = self.master.master.master
                app.log("✅ Text generation complete.")
                app.play_completion_sound()
                self._type_job = None
        
        type_word(0)

    def export_analysis(self):
        text = self.results_text.get("1.0", "end-1c")
        if not text:
            self.master.master.master.log("⚠️ No analysis to export!")
            return
            
        file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if file_path:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(text)
            self.master.master.master.log(f"Analysis report exported to {file_path}")

    def show_tutorial(self):
        from src.components.tutorial import TutorialWindow
        steps = [
            {"icon": "📝", "title": "Provide Text", "text": "Type or paste your text into the input box on the left, or use 'LOAD FILE' to load a .txt document."},
            {"icon": "🔍", "title": "Analyze & Summarize", "text": "Click 'FULL ANALYSIS' to tokenize, count frequencies, and run sentiment analysis. Use 'SUMMARIZE' for an extractive summary."},
            {"icon": "🧠", "title": "Markov Generation", "text": "Go to the 'Markov Gen' tab, click 'TRAIN MODEL' on your text, set a length, and 'GENERATE' completely new text based on the trained patterns!"},
            {"icon": "💾", "title": "Export Findings", "text": "Once analysis is complete, you can export a full PDF or text report using the 'EXPORT REPORT' button at the top."}
        ]
        TutorialWindow(self, steps=steps, title="NLP Tutorial")
