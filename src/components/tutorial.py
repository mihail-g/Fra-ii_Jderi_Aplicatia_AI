import customtkinter as ctk
from src.utils.config import ACCENT_COLOR

class TutorialWindow(ctk.CTkToplevel):
    def __init__(self, master, steps, title="Tutorial", on_complete=None):
        super().__init__(master)
        self.on_complete = on_complete
        
        # Get dynamic accent
        app = self.winfo_toplevel()
        self.current_accent = app.app_settings.get("accent_color", ACCENT_COLOR) if hasattr(app, "app_settings") else ACCENT_COLOR
        self.hover_color = app._get_hover_color(self.current_accent) if hasattr(app, "_get_hover_color") else "#144870"

        self.title(title)
        self.geometry("550x350")
        self.resizable(False, False)
        self.attributes('-topmost', True)
        self.overrideredirect(True) # Modal overlay look
        
        master.update_idletasks()
        master_x = master.winfo_rootx()
        master_y = master.winfo_rooty()
        master_w = master.winfo_width()
        master_h = master.winfo_height()
        
        x = master_x + (master_w - 550) // 2
        y = master_y + (master_h - 350) // 2
        self.geometry(f"+{x}+{y}")
        
        self.steps = steps
        self.current_step = 0
        
        self.main_frame = ctk.CTkFrame(self, corner_radius=20, border_width=2, border_color=self.current_accent)
        self.main_frame.pack(fill="both", expand=True)
        
        self.icon_lbl = ctk.CTkLabel(self.main_frame, text="", font=ctk.CTkFont(size=60))
        self.icon_lbl.pack(pady=(30, 10))
        
        self.title_lbl = ctk.CTkLabel(self.main_frame, text="", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_lbl.pack(pady=5)
        
        self.text_lbl = ctk.CTkLabel(self.main_frame, text="", font=ctk.CTkFont(size=15), wraplength=450, justify="center", text_color="gray")
        self.text_lbl.pack(pady=10, fill="x", padx=30)
        
        self.bottom_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.bottom_frame.pack(side="bottom", fill="x", pady=25, padx=30)
        
        self.progress_lbl = ctk.CTkLabel(self.bottom_frame, text="", text_color="gray", font=ctk.CTkFont(weight="bold"))
        self.progress_lbl.pack(side="left")
        
        self.next_btn = ctk.CTkButton(self.bottom_frame, text="Next ➔", command=self.next_step, width=120, height=35, font=ctk.CTkFont(weight="bold"))
        self.next_btn.pack(side="right")
        
        self.update_content()
        self.grab_set()
        
    def update_content(self):
        step = self.steps[self.current_step]
        self.icon_lbl.configure(text=step["icon"])
        self.title_lbl.configure(text=step["title"])
        self.text_lbl.configure(text=step["text"])
        self.progress_lbl.configure(text=f"STEP {self.current_step + 1} OF {len(self.steps)}")
        
        if self.current_step == len(self.steps) - 1:
            self.next_btn.configure(text="Finish ✓", fg_color="#2ecc71", hover_color="#27ae60")
        else:
            self.next_btn.configure(text="Next ➔", fg_color=self.current_accent, hover_color=self.hover_color)
            
    def next_step(self):
        if self.current_step < len(self.steps) - 1:
            self.current_step += 1
            self.update_content()
        else:
            self.grab_release()
            self.destroy()
            if self.on_complete:
                self.on_complete()
