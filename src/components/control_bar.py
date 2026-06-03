import customtkinter as ctk

class ControlBar(ctk.CTkFrame):
    def __init__(self, master, run_callback, stop_callback, reset_callback, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        # Get dynamic accent
        app = self.winfo_toplevel()
        current_accent = app.app_settings.get("accent_color", "#1f6aa5") if hasattr(app, "app_settings") else "#1f6aa5"
        hover_accent = app._get_hover_color(current_accent) if hasattr(app, "_get_hover_color") else "#144870"

        self.btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.btn_frame.pack(side="left")

        self.run_btn = ctk.CTkButton(self.btn_frame, text="▶ START", font=ctk.CTkFont(weight="bold"),
                                     command=run_callback, width=120, height=35, 
                                     fg_color="#2ecc71", hover_color="#27ae60") # Run stays green for UX, but hover is fixed
        self.run_btn.pack(side="left", padx=5)
        
        self.stop_btn = ctk.CTkButton(self.btn_frame, text="⏹ STOP", font=ctk.CTkFont(weight="bold"),
                                      command=stop_callback, width=120, height=35, 
                                      fg_color="#e74c3c", hover_color="#c0392b") # Stop stays red
        self.stop_btn.pack(side="left", padx=5)
        
        self.reset_btn = ctk.CTkButton(self.btn_frame, text="↺ RESET", font=ctk.CTkFont(weight="bold"),
                                       command=reset_callback, width=120, height=35, 
                                       fg_color=current_accent, hover_color=hover_accent)
        self.reset_btn.pack(side="left", padx=5)
        
        self.status_container = ctk.CTkFrame(self, fg_color="transparent")
        self.status_container.pack(side="right", padx=10)
        
        self.status_dot = ctk.CTkLabel(self.status_container, text="●", text_color="gray", font=ctk.CTkFont(size=20))
        self.status_dot.pack(side="left")
        
        self.status_label = ctk.CTkLabel(self.status_container, text="System Ready", font=ctk.CTkFont(size=13))
        self.status_label.pack(side="left", padx=5)

    def set_status(self, text, color="gray"):
        self.status_label.configure(text=text)
        self.status_dot.configure(text_color=color)
