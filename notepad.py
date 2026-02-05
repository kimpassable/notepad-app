import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import winsound
import threading

SOUNDS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds")

SOUND_EFFECTS = [
    "boom", "crash", "bang", "ding", "ping", "alert", "warn", "error",
    "tada", "wow", "oops", "beep", "buzz", "pop", "whoosh",
    "splash", "zap", "honk", "click", "siren", "whistle", "drum",
    "chime", "swoosh", "laugh",
]

THEMES = {
    "light": {
        "bg": "#ffffff",
        "fg": "#000000",
        "cursor": "#000000",
        "select_bg": "#0078d7",
        "select_fg": "#ffffff",
        "status_bg": "#f0f0f0",
        "status_fg": "#000000",
        "menubar_bg": "#f0f0f0",
        "menubar_fg": "#000000",
        "menubar_hover": "#e0e0e0",
        "menu_bg": "#f0f0f0",
        "menu_fg": "#000000",
        "menu_active_bg": "#0078d7",
        "menu_active_fg": "#ffffff",
        "scrollbar_bg": "#c1c1c1",
        "scrollbar_trough": "#e8e8e8",
        "scrollbar_active": "#a0a0a0",
    },
    "dark": {
        "bg": "#1e1e1e",
        "fg": "#d4d4d4",
        "cursor": "#d4d4d4",
        "select_bg": "#264f78",
        "select_fg": "#ffffff",
        "status_bg": "#007acc",
        "status_fg": "#ffffff",
        "menubar_bg": "#2d2d2d",
        "menubar_fg": "#d4d4d4",
        "menubar_hover": "#3e3e3e",
        "menu_bg": "#2d2d2d",
        "menu_fg": "#d4d4d4",
        "menu_active_bg": "#094771",
        "menu_active_fg": "#ffffff",
        "scrollbar_bg": "#424242",
        "scrollbar_trough": "#1e1e1e",
        "scrollbar_active": "#5a5a5a",
    },
}



class Notepad:
    def __init__(self, root):
        self.root = root
        self.root.title("Untitled - Notepad")
        self.root.geometry("800x600")
        self.file_path = None
        self.dark_mode = False

        self._setup_ttk_style()
        self._create_menubar()
        self._create_text_area()
        self._create_status_bar()
        self._bind_shortcuts()
        self._apply_theme()

    def _setup_ttk_style(self):
        self.style = ttk.Style()
        self.style.theme_use("clam")

    def _create_menubar(self):
        """Custom frame-based menubar for full theme control on Windows."""
        self.menubar_frame = tk.Frame(self.root)
        self.menubar_frame.pack(side=tk.TOP, fill=tk.X)

        self.menu_buttons = []
        menus = [
            ("File", self._build_file_menu),
            ("Edit", self._build_edit_menu),
            ("View", self._build_view_menu),
            ("Help", self._build_help_menu),
        ]
        for label, builder in menus:
            btn = tk.Menubutton(
                self.menubar_frame,
                text=label,
                padx=8,
                pady=2,
                relief=tk.FLAT,
                font=("Segoe UI", 9),
            )
            menu = builder(btn)
            btn.config(menu=menu)
            btn.pack(side=tk.LEFT)
            self.menu_buttons.append((btn, menu))

    def _build_file_menu(self, parent):
        menu = tk.Menu(parent, tearoff=0)
        menu.add_command(label="New", accelerator="Ctrl+N", command=self.new_file)
        menu.add_command(label="Open...", accelerator="Ctrl+O", command=self.open_file)
        menu.add_command(label="Save", accelerator="Ctrl+S", command=self.save_file)
        menu.add_command(label="Save As...", accelerator="Ctrl+Shift+S", command=self.save_as)
        menu.add_separator()
        menu.add_command(label="Exit", command=self.exit_app)
        return menu

    def _build_edit_menu(self, parent):
        menu = tk.Menu(parent, tearoff=0)
        menu.add_command(label="Undo", accelerator="Ctrl+Z", command=lambda: self.text.edit_undo())
        menu.add_command(label="Redo", accelerator="Ctrl+Y", command=lambda: self.text.edit_redo())
        menu.add_separator()
        menu.add_command(label="Cut", accelerator="Ctrl+X", command=lambda: self.text.event_generate("<<Cut>>"))
        menu.add_command(label="Copy", accelerator="Ctrl+C", command=lambda: self.text.event_generate("<<Copy>>"))
        menu.add_command(label="Paste", accelerator="Ctrl+V", command=lambda: self.text.event_generate("<<Paste>>"))
        menu.add_separator()
        menu.add_command(label="Select All", accelerator="Ctrl+A", command=self.select_all)
        return menu

    def _build_view_menu(self, parent):
        menu = tk.Menu(parent, tearoff=0)
        menu.add_command(label="Toggle Dark Mode", accelerator="Ctrl+D", command=self.toggle_theme)
        return menu

    def _build_help_menu(self, parent):
        menu = tk.Menu(parent, tearoff=0)
        menu.add_command(label="About", command=self.show_about)
        return menu

    def _create_text_area(self):
        self.frame = tk.Frame(self.root)
        self.frame.pack(fill=tk.BOTH, expand=True)

        self.scrollbar = ttk.Scrollbar(self.frame, orient=tk.VERTICAL)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.text = tk.Text(
            self.frame,
            wrap=tk.WORD,
            undo=True,
            font=("Consolas", 11),
            yscrollcommand=self.scrollbar.set,
            borderwidth=0,
            highlightthickness=0,
        )
        self.text.pack(fill=tk.BOTH, expand=True)
        self.scrollbar.config(command=self.text.yview)

        self.text.bind("<<Modified>>", self._on_modify)
        self.text.bind("<KeyRelease>", self._on_key_release)
        self.text.bind("<ButtonRelease-1>", self._update_status)

    def _create_status_bar(self):
        self.status = tk.Label(
            self.root, text="Line 1, Col 1", anchor=tk.W, padx=8, pady=2,
            font=("Segoe UI", 9),
        )
        self.status.pack(side=tk.BOTTOM, fill=tk.X)

    def _bind_shortcuts(self):
        self.root.bind("<Control-n>", lambda e: self.new_file())
        self.root.bind("<Control-o>", lambda e: self.open_file())
        self.root.bind("<Control-s>", lambda e: self.save_file())
        self.root.bind("<Control-Shift-S>", lambda e: self.save_as())
        self.root.bind("<Control-a>", lambda e: self.select_all())
        self.root.bind("<Control-d>", lambda e: self.toggle_theme())

    def _on_modify(self, event=None):
        if self.text.edit_modified():
            title = self.root.title()
            if not title.startswith("*"):
                self.root.title("*" + title)

    def _on_key_release(self, event=None):
        self._update_status()
        self._check_sound_trigger()

    def _check_sound_trigger(self):
        cursor = self.text.index(tk.INSERT)
        line, col = cursor.split(".")
        line_text = self.text.get(f"{line}.0", f"{line}.{col}")
        last_word = line_text.split()[-1].lower().strip(".,!?;:'\"") if line_text.split() else ""
        if last_word in SOUND_EFFECTS:
            wav_path = os.path.join(SOUNDS_DIR, f"{last_word}.wav")
            if os.path.exists(wav_path):
                threading.Thread(
                    target=winsound.PlaySound,
                    args=(wav_path, winsound.SND_FILENAME | winsound.SND_ASYNC),
                    daemon=True,
                ).start()

    def _update_status(self, event=None):
        cursor = self.text.index(tk.INSERT)
        line, col = cursor.split(".")
        self.status.config(text=f"Line {line}, Col {int(col) + 1}")

    def _update_title(self):
        name = self.file_path.split("/")[-1] if self.file_path else "Untitled"
        self.root.title(f"{name} - Notepad")
        self.text.edit_modified(False)

    def new_file(self):
        if not self._confirm_discard():
            return
        self.text.delete("1.0", tk.END)
        self.file_path = None
        self._update_title()

    def open_file(self):
        if not self._confirm_discard():
            return
        path = filedialog.askopenfilename(
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        if path:
            with open(path, "r", encoding="utf-8") as f:
                self.text.delete("1.0", tk.END)
                self.text.insert("1.0", f.read())
            self.file_path = path
            self._update_title()

    def save_file(self):
        if self.file_path:
            self._write_file(self.file_path)
        else:
            self.save_as()

    def save_as(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
        )
        if path:
            self._write_file(path)
            self.file_path = path
            self._update_title()

    def _write_file(self, path):
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.text.get("1.0", tk.END + "-1c"))
        self._update_title()

    def _confirm_discard(self):
        if self.text.edit_modified():
            result = messagebox.askyesnocancel(
                "Unsaved Changes", "Do you want to save changes?"
            )
            if result is None:
                return False
            if result:
                self.save_file()
        return True

    def select_all(self):
        self.text.tag_add(tk.SEL, "1.0", tk.END)
        self.text.mark_set(tk.INSERT, tk.END)
        return "break"

    def exit_app(self):
        if self._confirm_discard():
            self.root.destroy()

    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self._apply_theme()

    def _apply_theme(self):
        theme = THEMES["dark"] if self.dark_mode else THEMES["light"]

        # Root window
        self.root.config(bg=theme["bg"])

        # Text area
        self.text.config(
            bg=theme["bg"],
            fg=theme["fg"],
            insertbackground=theme["cursor"],
            selectbackground=theme["select_bg"],
            selectforeground=theme["select_fg"],
        )

        # Frame
        self.frame.config(bg=theme["bg"])

        # Custom menubar frame and buttons
        self.menubar_frame.config(bg=theme["menubar_bg"])
        for btn, menu in self.menu_buttons:
            btn.config(
                bg=theme["menubar_bg"],
                fg=theme["menubar_fg"],
                activebackground=theme["menubar_hover"],
                activeforeground=theme["menubar_fg"],
                highlightthickness=0,
                borderwidth=0,
            )
            menu.config(
                bg=theme["menu_bg"],
                fg=theme["menu_fg"],
                activebackground=theme["menu_active_bg"],
                activeforeground=theme["menu_active_fg"],
                borderwidth=1,
                relief=tk.FLAT,
            )

        # Scrollbar (ttk clam theme supports styling)
        self.style.configure(
            "Vertical.TScrollbar",
            background=theme["scrollbar_bg"],
            troughcolor=theme["scrollbar_trough"],
            arrowcolor=theme["fg"],
            borderwidth=0,
        )
        self.style.map(
            "Vertical.TScrollbar",
            background=[("active", theme["scrollbar_active"])],
        )

        # Status bar
        self.status.config(bg=theme["status_bg"], fg=theme["status_fg"])

    def show_about(self):
        messagebox.showinfo("About", "Simple Notepad\nBuilt with Python & Tkinter")


if __name__ == "__main__":
    root = tk.Tk()
    app = Notepad(root)
    root.protocol("WM_DELETE_WINDOW", app.exit_app)
    root.mainloop()
