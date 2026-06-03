import sys

import customtkinter as ctk
from PIL import Image

from src.app import JderuAIApp
from src.utils.config import COLOR_THEME, THEME


class SplashScreen(ctk.CTkToplevel):
    def __init__(self, master):
        super().__init__(master)

        # Center splash
        width = 600
        height = 400
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width / 2) - (width / 2)
        y = (screen_height / 2) - (height / 2)
        self.geometry(f"{width}x{height}+{int(x)}+{int(y)}")
        self.attributes("-topmost", True)

        # Using a splash attribute for Linux/Windows removes border but keeps OS compositing (round corners)
        if sys.platform.startswith("win"):
            self.overrideredirect(True)
            self.wm_attributes("-transparentcolor", "#000001")
            self.configure(fg_color="#000001")
        else:
            self.attributes("-type", "splash")

        # Dark stylish background frame
        self.bg_frame = ctk.CTkFrame(
            self, corner_radius=2, border_width=2, border_color="#1f6aa5"
        )
        self.bg_frame.pack(fill="both", expand=True, padx=2, pady=2)

        # Load logo
        logo_path = "assets/logo2.png"
        try:
            pil_logo = Image.open(logo_path)
            self.ctk_logo = ctk.CTkImage(
                light_image=pil_logo, dark_image=pil_logo, size=(420, 300)
            )
            ctk.CTkLabel(self.bg_frame, image=self.ctk_logo, text="").pack(
                pady=(20, 10)
            )
        except Exception:
            ctk.CTkLabel(
                self.bg_frame,
                text="JderuAI",
                font=ctk.CTkFont(size=60, weight="bold"),
                text_color="#1f6aa5",
            ).pack(pady=(60, 10))

        self.progress_lbl = ctk.CTkLabel(
            self.bg_frame,
            text="Preparing environment...",
            font=ctk.CTkFont(size=13, slant="italic"),
            text_color="gray",
        )
        self.progress_lbl.pack(pady=5)

        # Progress Bar
        self.progress = ctk.CTkProgressBar(
            self.bg_frame, width=300, height=10, corner_radius=5
        )
        self.progress.pack(pady=(15, 10))
        self.progress.set(0)


def main():
    # Set global appearance
    ctk.set_appearance_mode(THEME)
    ctk.set_default_color_theme(COLOR_THEME)

    # Initialize app but keep it hidden
    app = JderuAIApp()
    app.withdraw()

    # Show Splash
    splash = SplashScreen(app)
    splash.update()  # Force paint the window instantly

    def update_splash(msg, progress_val):
        if splash.winfo_exists():
            splash.progress_lbl.configure(text=msg)
            splash.progress.set(progress_val)
            splash.update()

    def start_loading():
        # Start REAL multi-threaded loading process by instantiating the heavy views
        app.initialize_views(progress_callback=update_splash)

        # Once views are loaded, destroy splash and show main app
        if splash.winfo_exists():
            splash.destroy()
        if app.winfo_exists():
            app.deiconify()

    # Start real loading after UI sets up
    app.after(100, start_loading)
    app.mainloop()


if __name__ == "__main__":
    main()
