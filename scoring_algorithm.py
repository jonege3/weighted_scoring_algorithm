import tkinter as tk
from tkinter import ttk, messagebox

def round_half(num):
    """Round to nearest 0.5."""
    return round(num * 2) / 2

def format_num(num):
    """Format so whole numbers don't show .0"""
    if num == int(num):
        return str(int(num))
    return f"{num:.1f}"

class RatingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Weighted Rating Calculator")

        # Categories and default weights
        self.categories = {
            "Story": 25,
            "Characters": 20,
            "Production": 15,
            "Music & Sound": 10,
            "Themes": 15,
            "Enjoyment": 15
        }

        self.weights = self.categories.copy()
        # Ratings now start at "5" (not "5.0")
        self.ratings = {cat: tk.StringVar(value=format_num(5)) for cat in self.categories}
        self.weight_vars = {cat: tk.StringVar(value=format_num(self.weights[cat])) for cat in self.categories}

        ttk.Label(root, text="Adjust Importance Weights", font=("Arial", 14, "bold")).pack(pady=10)
        self.create_weight_controls()

        ttk.Label(root, text="Rate Each Category (0–10)", font=("Arial", 14, "bold")).pack(pady=10)
        self.create_rating_inputs()

        # Total weight label
        self.total_label = ttk.Label(root, text="Total Weight: 100%", font=("Arial", 11, "italic"))
        self.total_label.pack(pady=5)

        # Calculate button
        ttk.Button(root, text="Calculate Final Score", command=self.update_score).pack(pady=15)

        # Result label
        self.result_label = ttk.Label(root, text="Final Score: --/10", font=("Arial", 16, "bold"))
        self.result_label.pack(pady=10)

        self.update_total_label()

    def create_weight_controls(self):
        frame = ttk.Frame(self.root)
        frame.pack(pady=10)
        self.weight_labels = {}

        for cat, default in self.categories.items():
            row = ttk.Frame(frame)
            row.pack(pady=3, fill="x")

            ttk.Label(row, text=f"{cat}:", width=15).pack(side="left", padx=5)
            entry = ttk.Entry(row, width=6, textvariable=self.weight_vars[cat])
            entry.pack(side="left", padx=5)
            entry.bind("<FocusOut>", lambda e, c=cat: self.weight_entry_changed(c))
            self.weight_labels[cat] = ttk.Label(row, text=f"{format_num(default)}%")
            self.weight_labels[cat].pack(side="left", padx=10)

    def create_rating_inputs(self):
        frame = ttk.Frame(self.root)
        frame.pack(pady=10)
        self.rating_entries = {}

        for cat in self.categories:
            row = ttk.Frame(frame)
            row.pack(pady=3, fill="x")

            ttk.Label(row, text=f"{cat}:", width=15).pack(side="left", padx=5)
            entry = ttk.Entry(row, width=6, textvariable=self.ratings[cat])
            entry.pack(side="left", padx=10)
            entry.bind("<FocusOut>", lambda e, c=cat: self.rating_entry_changed(c))
            self.rating_entries[cat] = entry

    def weight_entry_changed(self, category):
        """Handle weight input, round to nearest 0.5."""
        try:
            value = round_half(float(self.weight_vars[category].get()))
        except ValueError:
            value = self.weights[category]

        value = max(0, min(100, value))
        self.weights[category] = value
        self.weight_vars[category].set(format_num(value))
        self.update_total_label()

    def rating_entry_changed(self, category):
        """Handle rating input, round to nearest 0.5."""
        try:
            value = round_half(float(self.ratings[category].get()))
        except ValueError:
            value = 0
        value = max(0, min(10, value))
        self.ratings[category].set(format_num(value))

    def update_total_label(self):
        """Update total weight label color and value."""
        total = sum(self.weights.values())
        color = "red" if abs(total - 100) > 0.01 else "black"
        for cat in self.weights:
            self.weight_labels[cat].config(text=f"{format_num(self.weights[cat])}%")
        self.total_label.config(text=f"Total Weight: {format_num(total)}%", foreground=color)
        return total

    def update_score(self):
        """Calculate final score only if total weight = 100%."""
        total = self.update_total_label()
        if abs(total - 100) > 0.01:
            messagebox.showerror("Invalid Weights", "Total weight must equal 100% before calculating.")
            return

        total_score = 0
        for cat in self.weights:
            try:
                rating = float(self.ratings[cat].get())
            except ValueError:
                rating = 0
            total_score += rating * (self.weights[cat] / 100)

        self.result_label.config(text=f"Final Score: {format_num(total_score)}/10")


if __name__ == "__main__":
    root = tk.Tk()
    app = RatingApp(root)
    root.geometry("400x600")
    root.mainloop()
