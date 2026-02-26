#!/usr/bin/env python3
"""
polytrig_synth/gui.py

Simple Tkinter GUI for PolyTrig Synthesizer.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import sys
from pathlib import Path
import threading

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from synthesizer import PolyTrigSynthesizer
from core.polynomial_engine import Polynomial


class PolyTrigGUI:
    """Simple GUI for PolyTrig Synthesizer"""

    def __init__(self, root):
        self.root = root
        self.root.title("PolyTrig Synthesizer")
        self.root.geometry("600x700")

        self.synth = PolyTrigSynthesizer()

        self.setup_ui()

    def setup_ui(self):
        """Setup the user interface"""
        # Title
        title = tk.Label(self.root, text="🎹 PolyTrig Synthesizer", 
                        font=("Helvetica", 20, "bold"))
        title.pack(pady=10)

        subtitle = tk.Label(self.root, text="Polynomial-Powered Lofi Beats",
                           font=("Helvetica", 12))
        subtitle.pack()

        # Polynomial Input
        poly_frame = tk.LabelFrame(self.root, text="Polynomial Equation", 
                                   font=("Helvetica", 12, "bold"))
        poly_frame.pack(fill="x", padx=20, pady=10)

        self.poly_var = tk.StringVar(value="4x^4 + 3x^5 + 2x^3")
        poly_entry = tk.Entry(poly_frame, textvariable=self.poly_var,
                             font=("Courier", 12), justify="center")
        poly_entry.pack(fill="x", padx=10, pady=10)

        # Presets
        preset_frame = tk.Frame(poly_frame)
        preset_frame.pack(fill="x", padx=10, pady=5)

        tk.Label(preset_frame, text="Presets:").pack(side="left")

        self.presets = {
            "Warm Mellow": "2x^2 + 1x^3",
            "Harsh Digital": "8x^8 + 4x^9",
            "Classic Lofi": "4x^4 + 3x^5 + 2x^3",
            "Jazzy": "5x^3 + 3x^4 + 2x^5 + 1x^2",
            "Minimal": "3x^2 + 1x^4"
        }

        self.preset_var = tk.StringVar()
        preset_menu = ttk.Combobox(preset_frame, textvariable=self.preset_var,
                                   values=list(self.presets.keys()),
                                   state="readonly", width=20)
        preset_menu.pack(side="left", padx=5)
        preset_menu.bind("<<ComboboxSelected>>", self.on_preset_select)

        # Parameters
        params_frame = tk.LabelFrame(self.root, text="Parameters",
                                     font=("Helvetica", 12, "bold"))
        params_frame.pack(fill="x", padx=20, pady=10)

        # BPM
        tk.Label(params_frame, text="BPM:").grid(row=0, column=0, padx=5, pady=5)
        self.bpm_var = tk.IntVar(value=85)
        bpm_spin = tk.Spinbox(params_frame, from_=60, to=150, 
                             textvariable=self.bpm_var, width=10)
        bpm_spin.grid(row=0, column=1, padx=5, pady=5)

        # Pattern
        tk.Label(params_frame, text="Pattern:").grid(row=0, column=2, padx=5, pady=5)
        self.pattern_var = tk.StringVar(value="chill")
        pattern_menu = ttk.Combobox(params_frame, textvariable=self.pattern_var,
                                    values=["boom_bap", "chill", "jazzy", "minimal", "trap"],
                                    state="readonly", width=15)
        pattern_menu.grid(row=0, column=3, padx=5, pady=5)

        # Bars
        tk.Label(params_frame, text="Bars:").grid(row=1, column=0, padx=5, pady=5)
        self.bars_var = tk.IntVar(value=4)
        bars_spin = tk.Spinbox(params_frame, from_=1, to=16,
                              textvariable=self.bars_var, width=10)
        bars_spin.grid(row=1, column=1, padx=5, pady=5)

        # Key
        tk.Label(params_frame, text="Key:").grid(row=1, column=2, padx=5, pady=5)
        self.key_var = tk.StringVar(value="A")
        key_menu = ttk.Combobox(params_frame, textvariable=self.key_var,
                               values=["A", "B", "C", "D", "E", "F", "G"],
                               state="readonly", width=5)
        key_menu.grid(row=1, column=3, padx=5, pady=5)

        # Output Type
        type_frame = tk.LabelFrame(self.root, text="Output Type",
                                   font=("Helvetica", 12, "bold"))
        type_frame.pack(fill="x", padx=20, pady=10)

        self.output_type = tk.StringVar(value="beat")
        tk.Radiobutton(type_frame, text="Lofi Beat", 
                      variable=self.output_type, value="beat").pack(anchor="w", padx=10)
        tk.Radiobutton(type_frame, text="Sound Effect",
                      variable=self.output_type, value="sfx").pack(anchor="w", padx=10)
        tk.Radiobutton(type_frame, text="Ambient Drone",
                      variable=self.output_type, value="drone").pack(anchor="w", padx=10)

        # Buttons
        button_frame = tk.Frame(self.root)
        button_frame.pack(fill="x", padx=20, pady=10)

        self.generate_btn = tk.Button(button_frame, text="🎵 Generate",
                                     command=self.generate,
                                     font=("Helvetica", 14, "bold"),
                                     bg="#4CAF50", fg="white",
                                     height=2)
        self.generate_btn.pack(fill="x", pady=5)

        self.analyze_btn = tk.Button(button_frame, text="📊 Analyze Polynomial",
                                    command=self.analyze,
                                    font=("Helvetica", 12),
                                    bg="#2196F3", fg="white")
        self.analyze_btn.pack(fill="x", pady=5)

        # Status
        self.status_var = tk.StringVar(value="Ready")
        status_bar = tk.Label(self.root, textvariable=self.status_var,
                             bd=1, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        # Analysis Results
        self.analysis_text = tk.Text(self.root, height=8, width=50,
                                    font=("Courier", 10))
        self.analysis_text.pack(fill="both", expand=True, padx=20, pady=10)
        self.analysis_text.insert("1.0", "Analysis results will appear here...")
        self.analysis_text.config(state=tk.DISABLED)

    def on_preset_select(self, event=None):
        """Handle preset selection"""
        preset_name = self.preset_var.get()
        if preset_name in self.presets:
            self.poly_var.set(self.presets[preset_name])

    def generate(self):
        """Generate audio in background thread"""
        self.status_var.set("Generating...")
        self.generate_btn.config(state=tk.DISABLED)

        thread = threading.Thread(target=self._generate_thread)
        thread.start()

    def _generate_thread(self):
        """Background generation"""
        try:
            poly_str = self.poly_var.get()
            output_type = self.output_type.get()

            if output_type == "beat":
                audio = self.synth.generate_beat(
                    poly_str,
                    bpm=self.bpm_var.get(),
                    pattern=self.pattern_var.get(),
                    length_bars=self.bars_var.get(),
                    key=self.key_var.get()
                )
                default_name = "beat.wav"
            elif output_type == "sfx":
                audio = self.synth.generate_sfx(poly_str, sound_type="impact")
                default_name = "sfx.wav"
            else:  # drone
                audio = self.synth.generate_drone(poly_str, duration=10.0)
                default_name = "drone.wav"

            # Ask for save location
            filename = filedialog.asksaveasfilename(
                defaultextension=".wav",
                filetypes=[("WAV files", "*.wav"), ("All files", "*.*")],
                initialfile=default_name
            )

            if filename:
                self.synth.export(audio, filename)
                self.status_var.set(f"Saved: {filename}")
                messagebox.showinfo("Success", f"Audio saved to:{filename}")
            else:
                self.status_var.set("Cancelled")

        except Exception as e:
            self.status_var.set(f"Error: {str(e)}")
            messagebox.showerror("Error", str(e))
        finally:
            self.generate_btn.config(state=tk.NORMAL)

    def analyze(self):
        """Analyze the polynomial"""
        try:
            poly_str = self.poly_var.get()
            analysis = self.synth.analyze_polynomial(poly_str)

            result = f"""Polynomial Analysis:
{'='*40}
Equation: {analysis['equation_str']}

Characteristics:
  Complexity: {analysis['complexity']} terms
  Brightness: {analysis['brightness']:.2f}
  Warmth: {analysis['warmth']:.2f}
  Aggression: {analysis['aggression']:.2f}

Recommendations:
  BPM: {analysis['recommended_bpm']}
  Pattern: {analysis['recommended_pattern']}
"""

            self.analysis_text.config(state=tk.NORMAL)
            self.analysis_text.delete("1.0", tk.END)
            self.analysis_text.insert("1.0", result)
            self.analysis_text.config(state=tk.DISABLED)

            self.status_var.set("Analysis complete")

        except Exception as e:
            messagebox.showerror("Error", str(e))


def main():
    root = tk.Tk()
    app = PolyTrigGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()
