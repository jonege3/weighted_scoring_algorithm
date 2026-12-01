import tkinter as tk
from tkinter import ttk, messagebox
import math
import os
import sys

def round_half(num):
    """Round to nearest 0.5."""
    return round(num * 2) / 2

def format_num(num):
    """Format so whole numbers don't show .0"""
    if num == int(num):
        return str(int(num))
    return f"{num:.1f}"

def resource_path(filename):
    """Find a bundled asset or a file beside this script."""
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, filename)

def parse_half_step(text, minimum, maximum):
    """Parse a finite number in range and round it to the nearest 0.5."""
    value = float(text)
    if not math.isfinite(value) or value < minimum or value > maximum:
        raise ValueError(f"Value must be between {minimum} and {maximum}")
    return round_half(value)

def weighted_score(ratings, weights):
    """Calculate a weighted score for ratings and weights."""
    total = sum(weights.values())
    if abs(total - 100) > 0.01:
        raise ValueError("Total weight must equal 100")
    return sum(ratings[category] * (weight / 100) for category, weight in weights.items())

class RatingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Weighted Rating Calculator")
        self.root.geometry("460x680")
        self.root.minsize(460, 680)
        self.root.iconbitmap(resource_path("app_icon.ico"))
        self.style = ttk.Style(root)
        self.style.configure("TButton", padding=(10, 6))
        self.style.configure("Invalid.TSpinbox", fieldbackground="#ffe6e6")
        self.content = ttk.Frame(root, padding=16)
        self.content.pack(fill="both", expand=True)

        # Categories and default weights
        self.categories = {
            "Story": 25,
            "Characters": 20,
            "Production": 15,
            "Music & Sound": 10,
            "Themes": 15,
            "Enjoyment": 15
        }

        self.default_weights = self.categories.copy()
        self.weights = self.default_weights.copy()
        # Ratings now start at "5" (not "5.0")
        self.ratings = {cat: tk.StringVar(value=format_num(5)) for cat in self.categories}
        self.weight_vars = {cat: tk.StringVar(value=format_num(self.weights[cat])) for cat in self.categories}

        ttk.Label(self.content, text="Weighted Rating", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        ttk.Label(
            self.content, text="Rate each category, then adjust its importance.",
            font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(2, 12))

        weight_group = ttk.LabelFrame(self.content, text="Importance weights", padding=(10, 8))
        weight_group.pack(fill="x", pady=(0, 4))
        self.create_weight_controls(weight_group)
        self.total_label = ttk.Label(weight_group, text="Total Weight: 100%", font=("Segoe UI", 10))
        self.total_label.pack(anchor="w", padx=5, pady=(6, 0))
        ttk.Button(
            self.content, text="Restore Default Weights",
            command=self.restore_default_weights
        ).pack(anchor="e", pady=(2, 10))

        rating_group = ttk.LabelFrame(self.content, text="Ratings (0–10)", padding=(10, 8))
        rating_group.pack(fill="x")
        self.create_rating_inputs(rating_group)

        ttk.Button(
            self.content, text="Calculate Final Score", command=self.update_score
        ).pack(fill="x", pady=6)

        self.result_label = ttk.Label(
            self.content, text="Final Score: --/10", font=("Segoe UI", 16, "bold")
        )
        self.result_label.pack(pady=(6, 0))

        self.update_total_label()

    def create_weight_controls(self, frame):
        self.weight_labels = {}
        self.weight_entries = {}
        self.weight_errors = {}

        for cat, default in self.categories.items():
            row = ttk.Frame(frame)
            row.pack(pady=3, fill="x")

            ttk.Label(row, text=f"{cat}:", width=15).pack(side="left", padx=5)
            entry = ttk.Spinbox(
                row, width=6, textvariable=self.weight_vars[cat],
                from_=0, to=100, increment=0.5,
                command=lambda c=cat: self.weight_entry_changed(c)
            )
            entry.pack(side="left", padx=5)
            entry.bind("<FocusOut>", lambda e, c=cat: self.weight_entry_changed(c))
            entry.bind("<KeyRelease>", lambda e, c=cat: self.validate_weight_entry(c))
            self.weight_entries[cat] = entry
            self.weight_labels[cat] = ttk.Label(row, text=f"Default: {format_num(default)}%")
            self.weight_labels[cat].pack(side="left", padx=8)
            self.weight_errors[cat] = ttk.Label(row, text="", foreground="red")
            self.weight_errors[cat].pack(side="left", padx=4)

    def create_rating_inputs(self, frame):
        self.rating_entries = {}
        self.rating_errors = {}

        for cat in self.categories:
            row = ttk.Frame(frame)
            row.pack(pady=3, fill="x")

            ttk.Label(row, text=f"{cat}:", width=15).pack(side="left", padx=5)
            entry = ttk.Spinbox(
                row, width=6, textvariable=self.ratings[cat],
                from_=0, to=10, increment=0.5,
                command=lambda c=cat: self.rating_entry_changed(c)
            )
            entry.pack(side="left", padx=10)
            entry.bind("<FocusOut>", lambda e, c=cat: self.rating_entry_changed(c))
            entry.bind("<KeyRelease>", lambda e, c=cat: self.validate_rating_entry(c))
            self.rating_entries[cat] = entry
            self.rating_errors[cat] = ttk.Label(row, text="", foreground="red")
            self.rating_errors[cat].pack(side="left", padx=4)

    def validate_weight_entry(self, category):
        try:
            parse_half_step(self.weight_vars[category].get(), 0, 100)
        except (ValueError, OverflowError):
            self.weight_entries[category].configure(style="Invalid.TSpinbox")
            self.weight_errors[category].configure(text="Use 0–100")
            return False
        self.weight_entries[category].configure(style="TSpinbox")
        self.weight_errors[category].configure(text="")
        return True

    def weight_entry_changed(self, category):
        """Validate and commit a weight, rounded to the nearest 0.5."""
        try:
            value = parse_half_step(self.weight_vars[category].get(), 0, 100)
        except (ValueError, OverflowError):
            self.validate_weight_entry(category)
            return False

        self.weight_entries[category].configure(style="TSpinbox")
        self.weight_errors[category].configure(text="")
        self.weights[category] = value
        self.weight_vars[category].set(format_num(value))
        self.update_total_label()
        return True

    def validate_rating_entry(self, category):
        try:
            parse_half_step(self.ratings[category].get(), 0, 10)
        except (ValueError, OverflowError):
            self.rating_entries[category].configure(style="Invalid.TSpinbox")
            self.rating_errors[category].configure(text="Use 0–10")
            return False
        self.rating_entries[category].configure(style="TSpinbox")
        self.rating_errors[category].configure(text="")
        return True

    def rating_entry_changed(self, category):
        """Validate and commit a rating, rounded to the nearest 0.5."""
        try:
            value = parse_half_step(self.ratings[category].get(), 0, 10)
        except (ValueError, OverflowError):
            self.validate_rating_entry(category)
            return False

        self.ratings[category].set(format_num(value))
        self.rating_entries[category].configure(style="TSpinbox")
        self.rating_errors[category].configure(text="")
        return True

    def restore_default_weights(self):
        """Restore the recommended weights."""
        self.weights = self.default_weights.copy()
        for category, value in self.weights.items():
            self.weight_vars[category].set(format_num(value))
            self.weight_entries[category].configure(style="TSpinbox")
            self.weight_errors[category].configure(text="")
        self.update_total_label()

    def update_total_label(self):
        """Update total weight label color and value."""
        total = sum(self.weights.values())
        color = "red" if abs(total - 100) > 0.01 else "black"
        self.total_label.config(text=f"Total Weight: {format_num(total)}%", foreground=color)
        return total

    def update_score(self):
        """Calculate final score only if total weight = 100%."""
        weights = {}
        valid = True
        for category in self.categories:
            if not self.weight_entry_changed(category):
                valid = False
            else:
                weights[category] = self.weights[category]
        if not valid:
            messagebox.showerror("Invalid Weight", "Invalid weight fields are marked in red. Enter values from 0 to 100.")
            return

        ratings = {}
        for category in self.categories:
            if not self.rating_entry_changed(category):
                valid = False
            else:
                ratings[category] = parse_half_step(self.ratings[category].get(), 0, 10)
        if not valid:
            messagebox.showerror("Invalid Rating", "Invalid rating fields are marked in red. Enter values from 0 to 10.")
            return

        total = sum(weights.values())
        if abs(total - 100) > 0.01:
            messagebox.showerror("Invalid Weights", "Total weight must equal 100% before calculating.")
            return

        total_score = weighted_score(ratings, weights)
        self.result_label.config(text=f"Final Score: {format_num(total_score)}/10")


if __name__ == "__main__":
    root = tk.Tk()
    app = RatingApp(root)
    root.mainloop()
