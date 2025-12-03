import os
import shutil
import tkinter as tk
from tkinter import messagebox, filedialog, ttk

FILE_TYPES = {
    "Videos": [".mp4", ".mkv", ".mov", ".srt"],
    "Pictures": [".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp", ".bmp", ".heic", ".ico"],
    "Documents": [".pdf", ".ris", ".docx", ".txt", ".xlsx", ".pptx", ".ppt", ".csv", ".json"],
    "Music": [".mp3", ".wav"],
    "Installers": [".exe", ".msi", ".dmg"],
    "Archives": [".zip", ".rar", ".7z"],
}

CATEGORY_INFO = {
    "Videos": {"icon": "🎬", "color": "#f472b6"},
    "Pictures": {"icon": "🖼️", "color": "#60a5fa"},
    "Documents": {"icon": "📄", "color": "#fbbf24"},
    "Music": {"icon": "🎵", "color": "#a78bfa"},
    "Installers": {"icon": "💿", "color": "#34d399"},
    "Archives": {"icon": "📦", "color": "#fb923c"},
}


def organize_folder(folder_path):
    """Organize files and return results dict"""
    results = {cat: [] for cat in FILE_TYPES.keys()}

    FOLDER_PATHS = {
        "Videos": os.path.join(folder_path, "videos"),
        "Pictures": os.path.join(folder_path, "pictures"),
        "Documents": os.path.join(folder_path, "documents"),
        "Music": os.path.join(folder_path, "music"),
        "Installers": os.path.join(folder_path, "installers"),
        "Archives": os.path.join(folder_path, "archives"),
    }

    for file in os.listdir(folder_path):
        file_path = os.path.join(folder_path, file)

        if os.path.isfile(file_path):
            _, ext = os.path.splitext(file)
            ext = ext.lower()

            for category, extensions in FILE_TYPES.items():
                if ext in extensions:
                    destination = FOLDER_PATHS[category]
                    os.makedirs(destination, exist_ok=True)
                    shutil.move(file_path, os.path.join(destination, file))
                    results[category].append(file)
                    break

    return results


class AnimatedButton(tk.Canvas):
    """Custom button with hover and click animations"""
    
    def __init__(self, parent, text, command, width=140, height=38, 
                 bg_color="#2a2a2a", hover_color="#3a3a3a", 
                 text_color="#ffffff", accent=None, **kwargs):
        super().__init__(parent, width=width, height=height, 
                        bg=parent["bg"], highlightthickness=0, **kwargs)
        
        self.command = command
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.click_color = self._darken_color(hover_color)
        self.accent = accent or bg_color
        self.text_color = text_color
        self.width = width
        self.height = height
        self.text = text
        self.radius = 10
        self.scale = 1.0
        self._animating = False
        
        self._draw(self.bg_color)
        
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)
        self.bind("<ButtonRelease-1>", self._on_release)
    
    def _darken_color(self, hex_color):
        r = max(0, int(hex_color[1:3], 16) - 20)
        g = max(0, int(hex_color[3:5], 16) - 20)
        b = max(0, int(hex_color[5:7], 16) - 20)
        return f"#{r:02x}{g:02x}{b:02x}"
    
    def _draw(self, fill_color, scale=1.0):
        self.delete("all")
        r = self.radius
        w, h = self.width, self.height
        
        # Calculate offset for scaling effect
        offset_x = (1 - scale) * w / 2
        offset_y = (1 - scale) * h / 2
        
        # Adjusted dimensions
        aw = w * scale
        ah = h * scale
        ar = r * scale
        
        # Draw rounded rectangle with scaling
        x1, y1 = offset_x, offset_y
        x2, y2 = offset_x + aw, offset_y + ah
        
        # Rounded corners
        self.create_arc(x1, y1, x1 + ar*2, y1 + ar*2, start=90, extent=90, fill=fill_color, outline="")
        self.create_arc(x2 - ar*2, y1, x2, y1 + ar*2, start=0, extent=90, fill=fill_color, outline="")
        self.create_arc(x1, y2 - ar*2, x1 + ar*2, y2, start=180, extent=90, fill=fill_color, outline="")
        self.create_arc(x2 - ar*2, y2 - ar*2, x2, y2, start=270, extent=90, fill=fill_color, outline="")
        self.create_rectangle(x1 + ar, y1, x2 - ar, y2, fill=fill_color, outline="")
        self.create_rectangle(x1, y1 + ar, x2, y2 - ar, fill=fill_color, outline="")
        
        # Text
        self.create_text(w/2, h/2, text=self.text, fill=self.text_color, 
                        font=("SF Pro Display", int(13 * scale), "bold"))
    
    def _on_enter(self, e):
        if not self._animating:
            self._draw(self.hover_color)
    
    def _on_leave(self, e):
        if not self._animating:
            self._draw(self.bg_color)
    
    def _on_click(self, e):
        self._animating = True
        self._animate_press(0.95)
    
    def _on_release(self, e):
        self._animate_release(0.95)
        if self.command:
            self.after(100, self.command)
    
    def _animate_press(self, target_scale):
        self._draw(self.click_color, target_scale)
    
    def _animate_release(self, current_scale):
        if current_scale < 1.0:
            new_scale = min(1.0, current_scale + 0.02)
            self._draw(self.hover_color, new_scale)
            self.after(10, lambda: self._animate_release(new_scale))
        else:
            self._animating = False
            self._draw(self.bg_color)


class CategoryCard(tk.Frame):
    """Animated card showing category results"""
    
    def __init__(self, parent, category, files, delay=0, colors=None):
        super().__init__(parent, bg=colors["surface"])
        self.colors = colors
        self.category = category
        self.files = files
        self.info = CATEGORY_INFO[category]
        self._alpha = 0
        self._y_offset = 20
        
        self.configure(highlightbackground="#333333", highlightthickness=1)
        
        self._create_content()
        
        # Start animation after delay
        self.after(delay, self._animate_in)
    
    def _create_content(self):
        inner = tk.Frame(self, bg=self.colors["surface"])
        inner.pack(fill="both", expand=True, padx=12, pady=10)
        
        # Icon with colored background
        icon_frame = tk.Frame(inner, bg=self.info["color"], width=36, height=36)
        icon_frame.pack_propagate(False)
        icon_frame.pack(anchor="w")
        
        icon_label = tk.Label(icon_frame, text=self.info["icon"], 
                             font=("SF Pro Display", 16), bg=self.info["color"])
        icon_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # Category name
        name_label = tk.Label(inner, text=self.category, 
                             font=("SF Pro Display", 11, "bold"),
                             bg=self.colors["surface"], fg=self.colors["text"])
        name_label.pack(anchor="w", pady=(8, 2))
        
        # File count
        count = len(self.files)
        count_text = f"{count} file{'s' if count != 1 else ''}"
        count_label = tk.Label(inner, text=count_text,
                              font=("SF Pro Text", 10),
                              bg=self.colors["surface"], fg=self.info["color"])
        count_label.pack(anchor="w")
    
    def _animate_in(self):
        # Simple fade-in by updating visibility
        self.lift()


class FileOrganizerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AutoOrganizer")
        self.root.geometry("580x720")
        self.root.resizable(False, False)
        
        # Color scheme
        self.colors = {
            "bg": "#0f0f0f",
            "surface": "#1a1a1a",
            "surface_light": "#262626",
            "accent": "#6366f1",
            "accent_hover": "#818cf8",
            "success": "#22c55e",
            "text": "#f5f5f5",
            "text_secondary": "#a1a1aa",
            "text_muted": "#71717a",
        }
        
        self.root.configure(bg=self.colors["bg"])
        self.folder_path_var = tk.StringVar(value="No folder selected")
        
        # Start with fade-in animation
        self.root.attributes('-alpha', 0)
        self._create_ui()
        self._fade_in_window()
    
    def _fade_in_window(self, alpha=0):
        if alpha < 1:
            self.root.attributes('-alpha', alpha)
            self.root.after(20, lambda: self._fade_in_window(alpha + 0.05))
        else:
            self.root.attributes('-alpha', 1)
    
    def _create_ui(self):
        # Main container
        self.main_frame = tk.Frame(self.root, bg=self.colors["bg"])
        self.main_frame.pack(fill="both", expand=True, padx=30, pady=25)
        
        # Header with animation
        self._create_header()
        
        # Folder selection card
        self._create_folder_card()
        
        # Sort button
        self.sort_btn = AnimatedButton(self.main_frame, "✨  Sort Files", self.run_sorter,
                                       width=520, height=48, bg_color=self.colors["accent"],
                                       hover_color=self.colors["accent_hover"], 
                                       text_color="#ffffff")
        self.sort_btn.pack(pady=(10, 20))
        
        # Results grid area (initially hidden)
        self.grid_frame = tk.Frame(self.main_frame, bg=self.colors["bg"])
        self.grid_frame.pack(fill="x", pady=(0, 15))
        
        # Activity log section
        self._create_log_section()
    
    def _create_header(self):
        header_frame = tk.Frame(self.main_frame, bg=self.colors["bg"])
        header_frame.pack(fill="x", pady=(0, 20))
        
        # Animated title area
        title_frame = tk.Frame(header_frame, bg=self.colors["bg"])
        title_frame.pack()
        
        # Pulsing icon
        self.icon_label = tk.Label(title_frame, text="📂", font=("SF Pro Display", 32), 
                                   bg=self.colors["bg"])
        self.icon_label.pack(side="left", padx=(0, 12))
        self._pulse_icon()
        
        title_label = tk.Label(title_frame, text="AutoOrganizer", 
                              font=("SF Pro Display", 26, "bold"),
                              bg=self.colors["bg"], fg=self.colors["text"])
        title_label.pack(side="left")
        
        subtitle = tk.Label(header_frame, text="Automatically sort your files into organized folders",
                           font=("SF Pro Text", 12), bg=self.colors["bg"], 
                           fg=self.colors["text_muted"])
        subtitle.pack(pady=(10, 0))
    
    def _pulse_icon(self):
        """Subtle breathing animation for the icon"""
        import math
        self._pulse_step = getattr(self, '_pulse_step', 0)
        
        # Calculate scale using sine wave
        scale = 1 + 0.03 * math.sin(self._pulse_step * 0.1)
        size = int(32 * scale)
        
        self.icon_label.configure(font=("SF Pro Display", size))
        self._pulse_step += 1
        
        self.root.after(50, self._pulse_icon)
    
    def _create_folder_card(self):
        card_frame = tk.Frame(self.main_frame, bg=self.colors["surface"], 
                             highlightbackground="#333333", highlightthickness=1)
        card_frame.pack(fill="x", pady=(0, 10))
        
        card_inner = tk.Frame(card_frame, bg=self.colors["surface"])
        card_inner.pack(fill="x", padx=20, pady=18)
        
        # Header row
        header_row = tk.Frame(card_inner, bg=self.colors["surface"])
        header_row.pack(fill="x")
        
        folder_icon = tk.Label(header_row, text="📁", font=("SF Pro Display", 12),
                              bg=self.colors["surface"])
        folder_icon.pack(side="left")
        
        folder_label = tk.Label(header_row, text="TARGET FOLDER", 
                               font=("SF Pro Text", 10, "bold"),
                               bg=self.colors["surface"], fg=self.colors["text_muted"])
        folder_label.pack(side="left", padx=(6, 0))
        
        # Path and browse row
        path_frame = tk.Frame(card_inner, bg=self.colors["surface"])
        path_frame.pack(fill="x", pady=(10, 0))
        
        self.path_label = tk.Label(path_frame, textvariable=self.folder_path_var,
                                   font=("SF Mono", 11), bg=self.colors["surface"],
                                   fg=self.colors["accent"], anchor="w", 
                                   wraplength=380, justify="left")
        self.path_label.pack(side="left", fill="x", expand=True)
        
        browse_btn = AnimatedButton(path_frame, "Browse", self.choose_folder,
                                   width=100, height=34, bg_color=self.colors["surface_light"],
                                   hover_color="#3a3a3a", text_color=self.colors["text"])
        browse_btn.pack(side="right")
    
    def _create_log_section(self):
        log_header = tk.Frame(self.main_frame, bg=self.colors["bg"])
        log_header.pack(fill="x", pady=(0, 8))
        
        log_icon = tk.Label(log_header, text="📋", font=("SF Pro Display", 11),
                           bg=self.colors["bg"])
        log_icon.pack(side="left")
        
        log_label = tk.Label(log_header, text="ACTIVITY LOG", 
                            font=("SF Pro Text", 10, "bold"),
                            bg=self.colors["bg"], fg=self.colors["text_muted"])
        log_label.pack(side="left", padx=(6, 0))
        
        # Log frame with border
        log_frame = tk.Frame(self.main_frame, bg="#333333")
        log_frame.pack(fill="both", expand=True)
        
        log_inner = tk.Frame(log_frame, bg=self.colors["surface"])
        log_inner.pack(fill="both", expand=True, padx=1, pady=1)
        
        self.log_box = tk.Text(log_inner, font=("SF Mono", 11), 
                               bg=self.colors["surface"], fg=self.colors["text_secondary"],
                               insertbackground=self.colors["text"], relief="flat",
                               padx=15, pady=12, spacing3=4, wrap="word", height=14)
        
        scrollbar = ttk.Scrollbar(log_inner, orient="vertical", command=self.log_box.yview)
        self.log_box.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side="right", fill="y")
        self.log_box.pack(side="left", fill="both", expand=True)
        
        # Configure text tags
        self.log_box.tag_configure("icon", font=("SF Pro Display", 12))
        self.log_box.tag_configure("filename", foreground=self.colors["text"], 
                                   font=("SF Mono", 11))
        self.log_box.tag_configure("arrow", foreground=self.colors["text_muted"],
                                   font=("SF Mono", 11))
        self.log_box.tag_configure("category", foreground=self.colors["success"],
                                   font=("SF Mono", 11, "bold"))
        self.log_box.tag_configure("header", foreground=self.colors["accent"],
                                   font=("SF Mono", 11, "bold"))
        
        # Style scrollbar
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Vertical.TScrollbar", 
                       background=self.colors["surface_light"],
                       troughcolor=self.colors["surface"],
                       borderwidth=0, relief="flat")
        
        # Welcome message with typing effect
        self._type_text("  ✨ Ready to organize your files!\n", 0)
    
    def _type_text(self, text, index):
        """Typing animation effect"""
        if index < len(text):
            self.log_box.insert(tk.END, text[index])
            self.log_box.see(tk.END)
            self.root.after(30, lambda: self._type_text(text, index + 1))
    
    def _clear_grid(self):
        """Clear the results grid"""
        for widget in self.grid_frame.winfo_children():
            widget.destroy()
    
    def _show_results_grid(self, results):
        """Display animated grid of sorted categories"""
        self._clear_grid()
        
        # Filter to only show categories with files
        active_results = {k: v for k, v in results.items() if v}
        
        if not active_results:
            return

        # Grid header
        header = tk.Label(self.grid_frame, text="📊  SORTED FILES SUMMARY", 
                         font=("SF Pro Text", 10, "bold"),
                         bg=self.colors["bg"], fg=self.colors["text_muted"])
        header.pack(anchor="w", pady=(0, 10))
        
        # Create grid container
        grid_container = tk.Frame(self.grid_frame, bg=self.colors["bg"])
        grid_container.pack(fill="x")
        
        # Calculate grid layout (3 columns)
        columns = 3
        delay = 0
        
        for i, (category, files) in enumerate(active_results.items()):
            row = i // columns
            col = i % columns
            
            # Create card with staggered animation
            card = CategoryCard(grid_container, category, files, 
                               delay=delay, colors=self.colors)
            card.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
            
            delay += 100  # Stagger animation
        
        # Configure grid weights
        for c in range(columns):
            grid_container.columnconfigure(c, weight=1)
    
    def _animate_log_entry(self, file, category, delay):
        """Animate a single log entry"""
        def add_entry():
            info = CATEGORY_INFO[category]
            self.log_box.insert(tk.END, f"  {info['icon']}  ", "icon")
            self.log_box.insert(tk.END, f"{file}", "filename")
            self.log_box.insert(tk.END, f"  →  ", "arrow")
            self.log_box.insert(tk.END, f"{category}\n", "category")
            self.log_box.see(tk.END)
        
        self.root.after(delay, add_entry)
    
    def run_sorter(self):
        folder = self.folder_path_var.get()
        if not folder or folder == "No folder selected":
            messagebox.showwarning("No Folder", "Please select a folder first.")
            return

        # Clear previous results
        self.log_box.delete(1.0, tk.END)
        self._clear_grid()
        
        # Show processing message
        self.log_box.insert(tk.END, f"  🔄 Organizing: ", "header")
        self.log_box.insert(tk.END, f"{folder}\n\n", "filename")
        
        # Run organization
        results = organize_folder(folder)
        
        # Count total files
        total_files = sum(len(files) for files in results.values())
        
        if total_files > 0:
            # Animate log entries
            delay = 100
            for category, files in results.items():
                for file in files:
                    self._animate_log_entry(file, category, delay)
                    delay += 80  # Stagger each entry
            
            # Show grid after entries
            self.root.after(delay + 200, lambda: self._show_results_grid(results))
            
            # Success message
            def show_success():
                self.log_box.insert(tk.END, f"\n  ✅ ", "icon")
                self.log_box.insert(tk.END, f"Sorted {total_files} file{'s' if total_files != 1 else ''}!\n", "category")
                self.log_box.see(tk.END)
            
            self.root.after(delay + 100, show_success)
        else:
            self.log_box.insert(tk.END, "\n  ℹ️  No matching files found to organize.\n", "")
    
    def choose_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.folder_path_var.set(folder)
            
            # Animate path label color
            self._flash_path_label()
    
    def _flash_path_label(self):
        """Flash animation when folder is selected"""
        colors = [self.colors["success"], self.colors["accent"]]
        
        def flash(i):
            if i < len(colors):
                self.path_label.configure(fg=colors[i])
                self.root.after(200, lambda: flash(i + 1))
        
        flash(0)


if __name__ == "__main__":
    root = tk.Tk()
    app = FileOrganizerApp(root)
    root.mainloop()
