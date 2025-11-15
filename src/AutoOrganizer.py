import os
import shutil
import tkinter as tk
from tkinter import messagebox, filedialog
from tkinter import scrolledtext

FILE_TYPES = {
    "Videos": [".mp4", ".mkv", ".mov", ".srt"],
    "Pictures": [".jpg", ".jpeg", ".png", ".gif"],
    "Documents": [".pdf", ".ris", ".docx", ".txt", ".xlsx", ".pptx", ".ppt", ".csv", ".json"],
    "Music": [".mp3", ".wav"],
    "Installers": [".exe", ".msi", ".dmg"],
    "Archives": [".zip", ".rar", ".7z"],
}

# Sort process
def organize_folder(folder_path, log):
    moved_any = False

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

                    log.insert(tk.END, f"Moved {file} → {category}\n")
                    log.see(tk.END)

                    moved_any = True
                    break

    return moved_any


#UI Functions
def run_sorter():
    folder = folder_path_var.get()
    if not folder or folder == "No folder selected":
        messagebox.showwarning("Error", "Please choose a folder first.")
        return

    log_box.delete(1.0, tk.END)
    if organize_folder(folder, log_box):
        messagebox.showinfo("Done", "Files sorted successfully!")
    else:
        messagebox.showinfo("Done", "No files to sort.")


def choose_folder():
    folder = filedialog.askdirectory()
    if folder:
        folder_path_var.set(folder)


#DARK MODE
app = tk.Tk()
app.title("File Organizer – Dark Mode")
app.geometry("500x420")

# Colors
bg = "#1e1e1e"
fg = "#ffffff"
button_bg = "#2d2d2d"
button_fg = "#ffffff"
box_bg = "#252526"
box_fg = "#d4d4d4"

app.configure(bg=bg)

folder_path_var = tk.StringVar(value="No folder selected")

label = tk.Label(app, text="Select a folder to organize", font=("Arial", 12), bg=bg, fg=fg)
label.pack(pady=10)

path_label = tk.Label(app, textvariable=folder_path_var, fg="#4aa3ff", bg=bg)
path_label.pack()

browse_btn = tk.Button(app, text="Browse", command=choose_folder, font=("Arial", 11),
                       bg=button_bg, fg=button_fg, activebackground="#3c3c3c")
browse_btn.pack(pady=5)

sort_btn = tk.Button(app, text="Sort Now", command=run_sorter, font=("Arial", 12),
                     bg="#3c6e71", fg="white", activebackground="#355f62")
sort_btn.pack(pady=5)

log_box = scrolledtext.ScrolledText(app, width=55, height=12, font=("Arial", 10),
                                    bg=box_bg, fg=box_fg, insertbackground="white")
log_box.pack(pady=10)

app.mainloop()
