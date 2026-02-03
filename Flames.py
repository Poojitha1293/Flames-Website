"""
FLAMES Game (Tkinter) with Image Upload + File Upload + Bulk Export
Supports .jpg / .jpeg / .png images
Supports bulk testing of names via .txt file
Now includes export button for bulk results

Save as flames_app.py and run with Python 3.
Requires Pillow:
    pip install pillow
"""

import tkinter as tk
from tkinter import messagebox, filedialog
import os

# Optional Pillow for images
try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except Exception:
    PIL_AVAILABLE = False

# -------------------------
# Configuration / Theme
# -------------------------
COLORS = {
    "bg": "#ffffff",        # white background
    "card": "#f8f9fa",      # light card
    "accent": "#007BFF",    # blue accent
    "accent2": "#17a2b8",   # teal button
    "text": "#212529",      # dark text
    "muted": "#6c757d",     # muted grey
    "success": "#28a745",   # green
    "danger": "#dc3545",    # red
    "panel": "#e9ecef"      # soft grey panel
}

RESULT_MAP = {
    "F": ("Friends", "👫", "friends"),
    "L": ("Love", "❤️", "love"),
    "A": ("Affection", "😊", "affection"),
    "M": ("Marriage", "💍", "marriage"),
    "E": ("Enemies", "⚔️", "enemies"),
    "S": ("Sibling", "👨‍👩‍👧‍👦", "sibling")
}

# -------------------------
# FLAMES logic
# -------------------------
def normalize_name(name: str) -> str:
    """Lowercase and remove spaces and non-alpha characters."""
    return "".join(ch.lower() for ch in name if ch.isalpha())

def remaining_count(name1: str, name2: str) -> int:
    """Cancel out common letters and return remaining count."""
    a, b = list(name1), list(name2)
    i = 0
    while i < len(a):
        ch = a[i]
        if ch in b:
            b.remove(ch)
            a.pop(i)
        else:
            i += 1
    return len(a) + len(b)

def flames_result_from_count(count: int) -> str:
    """Run cyclic elimination to get FLAMES result letter."""
    if count <= 0:
        return 'S'
    flames = ['F', 'L', 'A', 'M', 'E', 'S']
    idx = 0
    while len(flames) > 1:
        elim_index = (idx + count - 1) % len(flames)
        flames.pop(elim_index)
        idx = elim_index % len(flames)
    return flames[0]

# -------------------------
# GUI
# -------------------------
class FlamesApp:
    def __init__(self, root):
        self.root = root
        root.title("FLAMES — Relationship Fun")
        root.geometry("780x540")
        root.configure(bg=COLORS["bg"])
        root.minsize(720, 480)

        # Top header
        header = tk.Frame(root, bg=COLORS["bg"])
        header.pack(fill="x", padx=14, pady=(12, 6))

        title = tk.Label(header, text="🔥 FLAMES", font=("Segoe UI", 24, "bold"),
                         fg=COLORS["accent"], bg=COLORS["bg"])
        title.pack(side="left")

        subtitle = tk.Label(header, text="Find relationship between two names",
                            font=("Segoe UI", 11), fg=COLORS["muted"], bg=COLORS["bg"])
        subtitle.pack(side="left", padx=(12, 6))

        # Card area
        card = tk.Frame(root, bg=COLORS["card"])
        card.pack(fill="both", expand=True, padx=14, pady=10)

        # Input fields
        input_frame = tk.Frame(card, bg=COLORS["card"])
        input_frame.pack(fill="x", padx=18, pady=(18, 6))

        tk.Label(input_frame, text="Name 1:", font=("Segoe UI", 12, "bold"),
                 fg=COLORS["text"], bg=COLORS["card"]).grid(row=0, column=0, sticky="w")
        self.name1_var = tk.StringVar()
        self.entry1 = tk.Entry(input_frame, textvariable=self.name1_var, font=("Segoe UI", 12),
                               bg=COLORS["panel"], fg=COLORS["text"], insertbackground=COLORS["text"], width=36)
        self.entry1.grid(row=0, column=1, padx=12, pady=6, sticky="w")

        tk.Label(input_frame, text="Name 2:", font=("Segoe UI", 12, "bold"),
                 fg=COLORS["text"], bg=COLORS["card"]).grid(row=1, column=0, sticky="w")
        self.name2_var = tk.StringVar()
        self.entry2 = tk.Entry(input_frame, textvariable=self.name2_var, font=("Segoe UI", 12),
                               bg=COLORS["panel"], fg=COLORS["text"], insertbackground=COLORS["text"], width=36)
        self.entry2.grid(row=1, column=1, padx=12, pady=6, sticky="w")

        # Buttons
        btn_frame = tk.Frame(card, bg=COLORS["card"])
        btn_frame.pack(fill="x", padx=18, pady=(6, 12))

        tk.Button(btn_frame, text="Calculate 🔍", font=("Segoe UI", 11, "bold"),
                  bg=COLORS["accent2"], fg="white", bd=0, padx=12, pady=8,
                  command=self.calculate).pack(side="left")

        tk.Button(btn_frame, text="Reset ♻️", font=("Segoe UI", 11, "bold"),
                  bg=COLORS["muted"], fg="white", bd=0, padx=12, pady=8,
                  command=self.reset).pack(side="left", padx=8)

        tk.Button(btn_frame, text="Load Images", font=("Segoe UI", 11),
                  bg=COLORS["panel"], fg=COLORS["text"], bd=0, padx=12, pady=8,
                  command=self.load_images).pack(side="left", padx=8)

        tk.Button(btn_frame, text="Load File 📂", font=("Segoe UI", 11),
                  bg=COLORS["accent"], fg="white", bd=0, padx=12, pady=8,
                  command=self.load_file).pack(side="left", padx=8)

        tk.Button(btn_frame, text="Quit ✖", font=("Segoe UI", 11, "bold"),
                  bg=COLORS["danger"], fg="white", bd=0, padx=12, pady=8,
                  command=self.root.destroy).pack(side="right")

        # Result area
        bottom = tk.Frame(card, bg=COLORS["card"])
        bottom.pack(fill="both", expand=True, padx=18, pady=(8, 18))

        result_panel = tk.Frame(bottom, bg=COLORS["panel"])
        result_panel.pack(side="left", fill="both", expand=True, padx=(0, 8), pady=6)

        self.icon_label = tk.Label(result_panel, text="🔥", font=("Segoe UI Emoji", 64),
                                   bg=COLORS["panel"], fg=COLORS["accent"])
        self.icon_label.pack(pady=(20, 6))

        self.result_label = tk.Label(result_panel, text="Result will appear here",
                                     font=("Segoe UI", 18, "bold"), bg=COLORS["panel"],
                                     fg=COLORS["text"], wraplength=320, justify="center")
        self.result_label.pack(pady=(6, 12), padx=12)

        self.detail_label = tk.Label(result_panel, text="", font=("Segoe UI", 11),
                                     bg=COLORS["panel"], fg=COLORS["muted"],
                                     wraplength=320, justify="center")
        self.detail_label.pack(padx=14, pady=(0, 18))

        # Explanation
        explain_panel = tk.Frame(bottom, bg=COLORS["card"])
        explain_panel.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=6)

        tk.Label(explain_panel, text="How it works", font=("Segoe UI", 14, "bold"),
                 fg=COLORS["accent"], bg=COLORS["card"]).pack(anchor="w", pady=(18, 6), padx=6)

        self.explain_text = tk.Text(explain_panel, bg=COLORS["panel"], fg=COLORS["muted"],
                                    bd=0, wrap="word", font=("Segoe UI", 11), height=10)
        self.explain_text.pack(fill="both", expand=True, padx=6, pady=(0, 12))
        self.explain_text.insert("1.0",
                                 "Enter two names and press Calculate.\n"
                                 "Or upload a file with multiple name pairs.\n"
                                 "1. Cancel common letters.\n"
                                 "2. Count remaining.\n"
                                 "3. Use count to eliminate letters F-L-A-M-E-S.\n"
                                 "4. Last letter = relationship result.")
        self.explain_text.config(state="disabled")

        self.loaded_images = {}
        self.entry1.bind("<Return>", lambda e: self.calculate())
        self.entry2.bind("<Return>", lambda e: self.calculate())

    # -----------------
    # UI Actions
    # -----------------
    def load_images(self):
        """Pick image files (.png / .jpg / .jpeg)"""
        if not PIL_AVAILABLE:
            messagebox.showinfo("Pillow missing", "Install Pillow:\n\npip install pillow")
            return
        filetypes = [("Image files", "*.png *.jpg *.jpeg")]
        paths = filedialog.askopenfilenames(title="Select result images", filetypes=filetypes)
        if not paths:
            return

        def try_load(path):
            try:
                img = Image.open(path).convert("RGBA")
                img = img.resize((140, 140), Image.LANCZOS)
                return ImageTk.PhotoImage(img)
            except Exception:
                return None

        loaded_count = 0
        for path in paths:
            base = os.path.splitext(os.path.basename(path))[0].lower()
            for key, (_, _, expected) in RESULT_MAP.items():
                if base == expected:
                    tkimg = try_load(path)
                    if tkimg:
                        self.loaded_images[key] = tkimg
                        loaded_count += 1
                    break

        if loaded_count > 0:
            messagebox.showinfo("Images loaded", f"Loaded {loaded_count} images.")
        else:
            messagebox.showwarning("No matches",
                                   "Please name your images as:\n"
                                   "friends, love, affection, marriage, enemies, sibling\n"
                                   "with .png/.jpg/.jpeg extensions.")

    def calculate(self):
        name1 = self.name1_var.get().strip()
        name2 = self.name2_var.get().strip()
        if not name1 or not name2:
            messagebox.showwarning("Input required", "Please enter both names.")
            return
        n1, n2 = normalize_name(name1), normalize_name(name2)
        if not n1 or not n2:
            messagebox.showwarning("Invalid input", "Names must contain alphabets.")
            return
        count = remaining_count(n1, n2)
        result_letter = flames_result_from_count(count)
        label, emoji, _ = RESULT_MAP[result_letter]

        if result_letter in self.loaded_images:
            self.icon_label.config(image=self.loaded_images[result_letter], text="")
            self.icon_label.image = self.loaded_images[result_letter]
        else:
            self.icon_label.config(image="", text=emoji, font=("Segoe UI Emoji", 64))

        self.result_label.config(text=f"{label}")
        self.detail_label.config(text=f"{name1} ↔ {name2}\nRemaining letters: {count}")

    def reset(self):
        self.name1_var.set("")
        self.name2_var.set("")
        self.icon_label.config(text="🔥", image="", font=("Segoe UI Emoji", 64))
        self.result_label.config(text="Result will appear here")
        self.detail_label.config(text="")
        self.explain_text.config(state="normal")
        self.explain_text.delete("1.0", "end")
        self.explain_text.insert("1.0",
                                 "Enter two names and press Calculate.\n"
                                 "Or upload a file with multiple name pairs.\n"
                                 "1. Cancel common letters.\n"
                                 "2. Count remaining.\n"
                                 "3. Use count to eliminate letters F-L-A-M-E-S.\n"
                                 "4. Last letter = relationship result.")
        self.explain_text.config(state="disabled")
        self.loaded_images = {}

    def load_file(self):
        """Load .txt file with name pairs and show results in scrollable window"""
        path = filedialog.askopenfilename(title="Select a text file",
                                          filetypes=[("Text files", "*.txt")])
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                lines = f.readlines()
        except Exception as e:
            messagebox.showerror("Error", f"Could not open file:\n{e}")
            return

        results = []
        for line in lines:
            if "," in line:
                parts = line.strip().split(",")
                if len(parts) >= 2:
                    name1, name2 = parts[0].strip(), parts[1].strip()
                    n1, n2 = normalize_name(name1), normalize_name(name2)
                    if n1 and n2:
                        count = remaining_count(n1, n2)
                        result_letter = flames_result_from_count(count)
                        label, _, _ = RESULT_MAP[result_letter]
                        results.append(f"{name1} ↔ {name2} → {label}")

        if results:
            self.show_bulk_results(results)
        else:
            messagebox.showwarning("No valid pairs",
                                   "Make sure file has lines like:\nRahul, Priya\nJohn, Alice")

    def show_bulk_results(self, results):
        """Show results in scrollable window with export option"""
        win = tk.Toplevel(self.root)
        win.title("Bulk Results")
        win.geometry("500x400")

        frame = tk.Frame(win)
        frame.pack(fill="both", expand=True)

        text_area = tk.Text(frame, wrap="word", font=("Segoe UI", 11))
        text_area.pack(side="left", fill="both", expand=True)

        scrollbar = tk.Scrollbar(frame, command=text_area.yview)
        scrollbar.pack(side="right", fill="y")
        text_area.config(yscrollcommand=scrollbar.set)

        text_area.insert("1.0", "\n".join(results))
        text_area.config(state="disabled")

        # Export button
        export_btn = tk.Button(win, text="Export Results 📄", bg=COLORS["success"], fg="white",
                               font=("Segoe UI", 11, "bold"),
                               command=lambda: self.export_results(results))
        export_btn.pack(pady=10)

    def export_results(self, results):
        """Export results to a text file"""
        path = filedialog.asksaveasfilename(defaultextension=".txt",
                                            filetypes=[("Text files", "*.txt")],
                                            title="Save Results As")
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(results))
            messagebox.showinfo("Exported", f"Results saved to:\n{path}")
        except Exception as e:
            messagebox.showerror("Error", f"Could not save file:\n{e}")

# -------------------------
# Boot
# -------------------------
def main():
    root = tk.Tk()
    app = FlamesApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
