import threading
import customtkinter as ctk
from src.algorithms.llm.local_llm import LocalLLMManager
from src.utils.config import ACCENT_COLOR

class LLMView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.llm_manager = LocalLLMManager()
        
        app = self.master.master.master
        self.current_accent = app.app_settings.get("accent_color", ACCENT_COLOR)
        self.hover_color = app._get_hover_color(self.current_accent)
        
        # Left Panel: Model Settings & Download
        self.settings_frame = ctk.CTkFrame(self, width=250)
        self.settings_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.settings_frame.grid_propagate(False)
        
        ctk.CTkLabel(self.settings_frame, text="LOCAL LLM", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(15, 5))
        ctk.CTkLabel(self.settings_frame, text="TinyLlama 1.1B (Q4_K_M)", font=ctk.CTkFont(size=10, slant="italic"), text_color="gray").pack(pady=(0, 20))
        
        self.status_label = ctk.CTkLabel(self.settings_frame, text="Status: Checking...", font=ctk.CTkFont(size=12))
        self.status_label.pack(pady=5)
        
        self.progress_bar = ctk.CTkProgressBar(self.settings_frame, width=200)
        self.progress_bar.pack(pady=10, padx=20)
        self.progress_bar.set(0)
        
        self.action_btn = ctk.CTkButton(self.settings_frame, text="Checking...", state="disabled",
                                       fg_color=self.current_accent, hover_color=self.hover_color, command=self.handle_action)
        self.action_btn.pack(pady=10, padx=20, fill="x")
        
        self.tutorial_btn = ctk.CTkButton(self.settings_frame, text="💡 HOW TO USE", command=self.show_tutorial,
                                          fg_color="transparent", border_width=1, border_color=self.current_accent)
        self.tutorial_btn.pack(pady=(30, 10), padx=20, fill="x")
        
        # Right Panel: Chat Interface
        self.chat_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.chat_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.chat_frame.grid_columnconfigure(0, weight=1)
        self.chat_frame.grid_rowconfigure(0, weight=1)
        
        self.chat_history = ctk.CTkTextbox(self.chat_frame, wrap="word", font=ctk.CTkFont(size=13))
        self.chat_history.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        self.chat_history.insert("end", "System: Welcome to the Local LLM Interface. Please download the model first if you haven't.\n\n")
        self.chat_history.configure(state="disabled")
        
        self.input_frame = ctk.CTkFrame(self.chat_frame, height=50, fg_color="transparent")
        self.input_frame.grid(row=1, column=0, sticky="ew")
        self.input_frame.grid_columnconfigure(0, weight=1)
        
        self.message_entry = ctk.CTkEntry(self.input_frame, placeholder_text="Type your message here...", font=ctk.CTkFont(size=13))
        self.message_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10), ipady=5)
        self.message_entry.bind("<Return>", lambda event: self.send_message())
        
        self.send_btn = ctk.CTkButton(self.input_frame, text="Send", width=80,
                                     fg_color=self.current_accent, hover_color=self.hover_color, command=self.send_message)
        self.send_btn.grid(row=0, column=1, sticky="e", ipady=5)
        
        self._check_model_status()

    def _check_model_status(self):
        if self.llm_manager.is_model_downloaded():
            self.status_label.configure(text="Status: Ready", text_color="#2ecc71")
            self.progress_bar.set(1.0)
            self.action_btn.configure(text="Model Downloaded", state="disabled")
        else:
            self.status_label.configure(text="Status: Not Downloaded", text_color="#e74c3c")
            self.progress_bar.set(0)
            self.action_btn.configure(text="Download Model (~680MB)", state="normal")

    def handle_action(self):
        if not self.llm_manager.is_model_downloaded():
            self.action_btn.configure(text="Downloading...", state="disabled")
            self.status_label.configure(text="Status: Downloading...", text_color="#f1c40f")
            
            def on_progress(p):
                self.after(0, lambda: self.progress_bar.set(p))
                
            def on_complete():
                self.after(0, self._check_model_status)
                self.master.master.master.log("✅ Local LLM Model Downloaded Successfully!")
                
            def on_error(e):
                self.after(0, lambda: self._handle_download_error(e))
                
            self.llm_manager.download_model(on_progress, on_complete, on_error)

    def _handle_download_error(self, error_msg):
        self.status_label.configure(text="Status: Download Failed", text_color="#e74c3c")
        self.action_btn.configure(text="Retry Download", state="normal")
        self.master.master.master.log(f"⚠️ Error downloading model: {error_msg}")

    def send_message(self):
        if not self.llm_manager.is_model_downloaded():
            self.master.master.master.log("⚠️ Please download the model first!")
            return
            
        user_text = self.message_entry.get().strip()
        if not user_text:
            return
            
        self.message_entry.delete(0, "end")
        self.send_btn.configure(state="disabled")
        self.message_entry.configure(state="disabled")
        
        self.chat_history.configure(state="normal")
        self.chat_history.insert("end", f"You: {user_text}\n", "user")
        self.chat_history.insert("end", "AI: ", "ai")
        self.chat_history.see("end")
        self.chat_history.configure(state="disabled")
        
        def generation_task():
            try:
                stream = self.llm_manager.generate_response_stream(user_text)
                for chunk in stream:
                    self.after(0, lambda c=chunk: self._append_chunk(c))
                self.after(0, self._finish_generation)
            except Exception as e:
                self.after(0, lambda err=str(e): self._handle_gen_error(err))

        threading.Thread(target=generation_task, daemon=True).start()

    def _append_chunk(self, chunk):
        self.chat_history.configure(state="normal")
        self.chat_history.insert("end", chunk)
        self.chat_history.see("end")
        self.chat_history.configure(state="disabled")

    def _finish_generation(self):
        self.chat_history.configure(state="normal")
        self.chat_history.insert("end", "\n\n")
        self.chat_history.see("end")
        self.chat_history.configure(state="disabled")
        self.send_btn.configure(state="normal")
        self.message_entry.configure(state="normal")
        self.message_entry.focus()

    def _handle_gen_error(self, error_msg):
        self.chat_history.configure(state="normal")
        self.chat_history.insert("end", f"\n[Error: {error_msg}]\n\n")
        self.chat_history.see("end")
        self.chat_history.configure(state="disabled")
        self.send_btn.configure(state="normal")
        self.message_entry.configure(state="normal")
        self.master.master.master.log(f"⚠️ Generation error: {error_msg}")

    def show_tutorial(self):
        from src.components.tutorial import TutorialWindow
        steps = [
            {"icon": "📥", "title": "Download Model", "text": "Click the Download button to fetch the TinyLlama model. It is ~680MB, so it may take a few minutes depending on your connection."},
            {"icon": "💬", "title": "Chat", "text": "Once downloaded, type your message into the bottom bar and hit Send to chat with the local AI. Inference runs entirely on your CPU."},
            {"icon": "🔒", "title": "Privacy", "text": "Because the model runs locally, your data never leaves your machine."}
        ]
        TutorialWindow(self, steps=steps, title="Local LLM Tutorial")
