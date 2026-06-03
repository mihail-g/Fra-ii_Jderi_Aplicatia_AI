import customtkinter as ctk
from src.utils.config import TEAM_INFO, ACCENT_COLOR
from PIL import Image
import os

class AboutView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        
        self.container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True, padx=20, pady=20)

        self.label = ctk.CTkLabel(self.container, text="👥 Project Team", font=ctk.CTkFont(size=32, weight="bold"))
        self.label.pack(pady=(40, 10))
        
        self.team_name = ctk.CTkLabel(self.container, text=TEAM_INFO['name'], 
                                     font=ctk.CTkFont(size=22, slant="italic"), text_color=ACCENT_COLOR)
        self.team_name.pack(pady=(0, 30))
        
        # Team Card
        self.info_card = ctk.CTkFrame(self.container, corner_radius=20, border_width=1)
        self.info_card.pack(pady=10, padx=40, fill="x")
        
        details_text = f"🎓 Academic Project: Artificial Intelligence Intelligence Workbench\n" \
                       f"📅 Year: {TEAM_INFO['year']}\n" \
                       f"🔬 Discipline: {TEAM_INFO['discipline']}\n" \
                       f"📜 License: MIT License"
        
        self.details = ctk.CTkLabel(self.info_card, text=details_text, font=ctk.CTkFont(size=16), justify="left")
        self.details.pack(pady=25, padx=30)

        # License & Project Context
        self.meta_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self.meta_frame.pack(pady=(10, 0), padx=40, fill="x")

        ctk.CTkLabel(self.meta_frame, text="🎓 Developed as a University Research Project for the AI Intelligence Workbench.\n"
                                           "Benchmarking and algorithm visualizations are designed for educational use.",
                     font=ctk.CTkFont(size=13, slant="italic"), text_color="gray", justify="left").pack(side="left")
        
        app = self.master.master.master
        current_accent = app.app_settings.get("accent_color", ACCENT_COLOR)
        hover_accent = app._get_hover_color(current_accent)

        self.license_badge = ctk.CTkButton(self.meta_frame, text="MIT LICENSE", width=120, height=28, corner_radius=8,
                                           font=ctk.CTkFont(size=11, weight="bold"),
                                           fg_color=current_accent, hover_color=hover_accent,
                                           command=self.show_license)
        self.license_badge.pack(side="right", padx=10)
        
        # Members Grid
        self.members_grid = ctk.CTkFrame(self.container, fg_color="transparent")
        self.members_grid.pack(pady=40, fill="x")
        
        for i, member in enumerate(TEAM_INFO["members"]):
            self.add_member_card(member, i)

    def show_license(self):
        from src.components.tutorial import TutorialWindow
        license_text = "MIT License\n\nCopyright (c) 2026 Mihail Gosman & Team\n\n" \
                       "Permission is hereby granted, free of charge, to any person obtaining a copy " \
                       "of this software and associated documentation files (the 'Software'), to deal " \
                       "in the Software without restriction, including without limitation the rights " \
                       "to use, copy, modify, merge, publish, distribute, sublicense, and/or sell " \
                       "copies of the Software, and to permit persons to whom the Software is " \
                       "furnished to do so, subject to the following conditions:\n\n" \
                       "The above copyright notice and this permission notice shall be included in all " \
                       "copies or substantial portions of the Software."
        
        steps = [{"icon": "📜", "title": "MIT License", "text": license_text}]
        TutorialWindow(self, steps=steps, title="Project Licensing")

    def add_member_card(self, member, index):
        card = ctk.CTkFrame(self.members_grid, corner_radius=15, width=280, height=350)
        card.pack(side="left", padx=15, pady=10, expand=True)
        card.pack_propagate(False)
        
        # Image Loading Logic
        photo_shown = False
        try:
            if os.path.exists(member["photo"]):
                # Load and crop to circle
                pil_img = Image.open(member["photo"]).convert("RGBA")
                
                # Make it square first
                width, height = pil_img.size
                size = min(width, height)
                left = (width - size) // 2
                top = (height - size) // 2
                pil_img = pil_img.crop((left, top, left + size, top + size))
                
                # Create circular mask
                mask = Image.new("L", (size, size), 0)
                from PIL import ImageDraw
                draw = ImageDraw.Draw(mask)
                draw.ellipse((0, 0, size, size), fill=255)
                
                # Apply mask
                output = Image.new("RGBA", (size, size), (0, 0, 0, 0))
                output.paste(pil_img, (0, 0), mask)
                
                ctk_img = ctk.CTkImage(light_image=output, dark_image=output, size=(160, 160))
                photo_label = ctk.CTkLabel(card, image=ctk_img, text="")
                photo_label.pack(pady=(25, 10))
                photo_shown = True
        except Exception as e:
            try:
                app = self.master.master.master
                app.log(f"Error processing {member['photo']}: {e}")
            except Exception:
                pass

        if not photo_shown:
            # Fallback to stylized icon if image missing
            photo_frame = ctk.CTkFrame(card, width=120, height=120, corner_radius=60, fg_color="#34495e")
            photo_frame.pack(pady=(30, 15))
            photo_frame.pack_propagate(False)
            ctk.CTkLabel(photo_frame, text="👤", font=ctk.CTkFont(size=60)).place(relx=0.5, rely=0.5, anchor="center")
        
        ctk.CTkLabel(card, text=member["name"], font=ctk.CTkFont(size=18, weight="bold")).pack(pady=5)
        ctk.CTkLabel(card, text=member["role"], 
                     font=ctk.CTkFont(size=14), text_color="gray").pack()
        
        # Social/Info buttons
        app = self.master.master.master
        current_accent = app.app_settings.get("accent_color", ACCENT_COLOR)
        transparent_hover = app._get_transparent_hover(current_accent)

        btn_frame = ctk.CTkFrame(card, fg_color="transparent")
        btn_frame.pack(side="bottom", pady=20)
        for icon in ["📧", "🔗", "🐙"]:
            ctk.CTkButton(btn_frame, text=icon, width=35, height=35, fg_color="transparent", 
                          border_width=1, border_color=current_accent,
                          hover_color=transparent_hover).pack(side="left", padx=5)
