import tkinter as tk
from tkinter import ttk, messagebox
import time


class PomodoroApp:
    BG = "#101827"
    CARD = "#1b2940"
    BUTTON = "#2b3d59"
    TEXT = "#f3f6fc"
    MUTED = "#aab8ce"
    RED = "#ef6b6b"
    GREEN = "#58c9a5"
    BLUE = "#76a9fa"

    def __init__(self, root):
        self.root = root
        self.root.title("Pomodoro Focus Timer")
        self.root.geometry("620x650")
        self.root.minsize(520, 580)
        self.root.configure(bg=self.BG)

        self.minutes = {"Focus": 25, "Short break": 5, "Long break": 15}
        self.mode = "Focus"
        self.remaining = self.minutes[self.mode] * 60
        self.deadline = None
        self.running = False
        self.after_id = None
        self.focus_sessions = 0
        self.sessions_per_long_break = 4

        self.task = tk.StringVar()
        self.time_text = tk.StringVar()
        self.mode_text = tk.StringVar()
        self.status = tk.StringVar(value="Enter a task, then press Start.")
        self.count_text = tk.StringVar()

        self.build_ui()
        self.refresh()
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def build_ui(self):
        wrap = tk.Frame(self.root, bg=self.BG, padx=28, pady=24)
        wrap.pack(fill="both", expand=True)

        header = tk.Frame(wrap, bg=self.BG)
        header.pack(fill="x")
        tk.Label(header, text="POMODORO", bg=self.BG, fg=self.TEXT,
                 font=("Segoe UI", 20, "bold")).pack(side="left")
        tk.Label(header, text="FOCUS  •  REST  •  REPEAT", bg=self.BG, fg=self.MUTED,
                 font=("Segoe UI", 9, "bold")).pack(side="right", pady=10)

        tk.Label(wrap, text="What are you working on?", bg=self.BG, fg=self.MUTED,
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(22, 7))
        self.task_entry = tk.Entry(wrap, textvariable=self.task, font=("Segoe UI", 12),
                                   bg=self.CARD, fg=self.TEXT, insertbackground=self.TEXT,
                                   relief="flat", bd=0)
        self.task_entry.pack(fill="x", ipady=11, padx=2)

        card = tk.Frame(wrap, bg=self.CARD, padx=22, pady=24)
        card.pack(fill="both", expand=True, pady=20)

        mode_row = tk.Frame(card, bg=self.CARD)
        mode_row.pack()
        self.mode_buttons = {}
        for mode in self.minutes:
            button = tk.Button(
                mode_row, text=mode, command=lambda m=mode: self.choose_mode(m),
                bg=self.BUTTON, fg=self.TEXT, activebackground="#405777",
                activeforeground=self.TEXT, relief="flat", bd=0,
                font=("Segoe UI", 9, "bold"), padx=12, pady=9, cursor="hand2"
            )
            button.pack(side="left", padx=4)
            self.mode_buttons[mode] = button

        tk.Label(card, textvariable=self.mode_text, bg=self.CARD, fg=self.MUTED,
                 font=("Segoe UI", 9, "bold")).pack(pady=(28, 0))
        tk.Label(card, textvariable=self.time_text, bg=self.CARD, fg=self.TEXT,
                 font=("Segoe UI", 70, "bold")).pack(pady=(0, 10))

        self.progress = ttk.Progressbar(card, maximum=100, mode="determinate")
        self.progress.pack(fill="x", padx=25, pady=(0, 22))

        actions = tk.Frame(card, bg=self.CARD)
        actions.pack()
        self.start_button = tk.Button(
            actions, text="Start", command=self.toggle_timer,
            bg=self.RED, fg="white", activebackground="#d95757",
            activeforeground="white", relief="flat", bd=0,
            font=("Segoe UI", 11, "bold"), padx=27, pady=12, cursor="hand2"
        )
        self.start_button.pack(side="left", padx=5)

        tk.Button(actions, text="Reset", command=self.reset_timer,
                  bg=self.BUTTON, fg=self.TEXT, activebackground="#405777",
                  activeforeground=self.TEXT, relief="flat", bd=0,
                  font=("Segoe UI", 10, "bold"), padx=20, pady=12,
                  cursor="hand2").pack(side="left", padx=5)
        tk.Button(actions, text="Skip", command=self.skip_session,
                  bg=self.BUTTON, fg=self.TEXT, activebackground="#405777",
                  activeforeground=self.TEXT, relief="flat", bd=0,
                  font=("Segoe UI", 10, "bold"), padx=20, pady=12,
                  cursor="hand2").pack(side="left", padx=5)

        bottom = tk.Frame(wrap, bg=self.BG)
        bottom.pack(fill="x")
        left = tk.Frame(bottom, bg=self.CARD, padx=15, pady=13)
        left.pack(side="left", fill="both", expand=True, padx=(0, 7))
        tk.Label(left, text="FOCUS SESSIONS", bg=self.CARD, fg=self.MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(left, textvariable=self.count_text, bg=self.CARD, fg=self.TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(6, 0))

        right = tk.Frame(bottom, bg=self.CARD, padx=15, pady=13)
        right.pack(side="left", fill="both", expand=True, padx=(7, 0))
        tk.Label(right, text="STATUS", bg=self.CARD, fg=self.MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(right, textvariable=self.status, bg=self.CARD, fg=self.TEXT,
                 font=("Segoe UI", 9), wraplength=220, justify="left").pack(anchor="w", pady=(6, 0))

        footer = tk.Frame(wrap, bg=self.BG)
        footer.pack(fill="x", pady=(13, 0))
        tk.Button(footer, text="Timer settings", command=self.open_settings,
                  bg=self.BG, fg=self.BLUE, activebackground=self.BG,
                  activeforeground=self.BLUE, relief="flat", bd=0,
                  font=("Segoe UI", 9, "bold"), cursor="hand2").pack(side="left")
        tk.Label(footer, text="A little focus goes a long way.", bg=self.BG,
                 fg=self.MUTED, font=("Segoe UI", 9)).pack(side="right")

    def duration(self):
        return self.minutes[self.mode] * 60

    def cancel_tick(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def choose_mode(self, mode):
        self.pause_timer()
        self.mode = mode
        self.remaining = self.duration()
        self.status.set(f"{mode} selected.")
        self.refresh()

    def toggle_timer(self):
        if self.running:
            self.pause_timer()
            self.status.set("Timer paused.")
            return

        self.running = True
        self.deadline = time.monotonic() + self.remaining
        self.start_button.config(text="Pause")
        self.status.set("Timer running. Stay focused!")
        self.tick()

    def pause_timer(self):
        if self.running and self.deadline is not None:
            self.remaining = max(0, round(self.deadline - time.monotonic()))
        self.running = False
        self.deadline = None
        self.cancel_tick()
        self.start_button.config(text="Resume" if self.remaining < self.duration() else "Start")

    def reset_timer(self):
        self.pause_timer()
        self.remaining = self.duration()
        self.status.set("Timer reset.")
        self.refresh()

    def skip_session(self):
        self.pause_timer()
        self.finish_session(skipped=True)

    def tick(self):
        if not self.running:
            return

        self.remaining = max(0, int(self.deadline - time.monotonic() + 0.999))
        self.refresh()

        if time.monotonic() >= self.deadline:
            self.running = False
            self.deadline = None
            self.after_id = None
            self.finish_session()
            return

        self.after_id = self.root.after(200, self.tick)

    def finish_session(self, skipped=False):
        finished = self.mode

        if finished == "Focus":
            if not skipped:
                self.focus_sessions += 1
            if not skipped and self.focus_sessions % self.sessions_per_long_break == 0:
                next_mode = "Long break"
            else:
                next_mode = "Short break" if not skipped else "Focus"
        else:
            next_mode = "Focus"

        self.mode = next_mode
        self.remaining = self.duration()
        if skipped:
            self.status.set(f"{finished} skipped. {next_mode} is ready.")
        else:
            self.status.set(f"{finished} complete! Time for {next_mode.lower()}.")
            self.root.bell()
            messagebox.showinfo("Pomodoro", f"{finished} complete!\nTime for {next_mode.lower()}.")
        self.refresh()

    def refresh(self):
        mins, secs = divmod(max(0, self.remaining), 60)
        self.time_text.set(f"{mins:02d}:{secs:02d}")
        self.mode_text.set(self.mode.upper())
        self.count_text.set(
            f"{self.focus_sessions} completed  •  "
            f"{self.focus_sessions % self.sessions_per_long_break} / "
            f"{self.sessions_per_long_break} toward long break"
        )

        color = {"Focus": self.RED, "Short break": self.GREEN, "Long break": self.BLUE}[self.mode]
        for name, button in self.mode_buttons.items():
            button.config(bg=color if name == self.mode else self.BUTTON,
                          fg="#101827" if name == self.mode else self.TEXT)

        total = self.duration()
        elapsed_percent = 100 * (1 - self.remaining / total) if total else 0
        self.progress["value"] = elapsed_percent
        if not self.running:
            self.start_button.config(text="Resume" if self.remaining < total else "Start")

    def open_settings(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Timer settings")
        dialog.configure(bg=self.BG)
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        panel = tk.Frame(dialog, bg=self.CARD, padx=22, pady=20)
        panel.pack(padx=14, pady=14, fill="both", expand=True)
        tk.Label(panel, text="Set timer lengths (minutes)", bg=self.CARD, fg=self.TEXT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 12))

        fields = {}
        for name, value in self.minutes.items():
            line = tk.Frame(panel, bg=self.CARD)
            line.pack(fill="x", pady=6)
            tk.Label(line, text=name, bg=self.CARD, fg=self.MUTED,
                     font=("Segoe UI", 10)).pack(side="left")
            entry = tk.Entry(line, width=7, justify="center", font=("Segoe UI", 10))
            entry.insert(0, str(value))
            entry.pack(side="right", ipady=4)
            fields[name] = entry

        def save():
            try:
                new_values = {name: int(entry.get()) for name, entry in fields.items()}
                if any(value < 1 or value > 180 for value in new_values.values()):
                    raise ValueError
            except ValueError:
                messagebox.showerror("Invalid value", "Use whole numbers from 1 to 180.", parent=dialog)
                return

            self.pause_timer()
            self.minutes.update(new_values)
            self.remaining = self.duration()
            self.status.set("Timer settings saved.")
            self.refresh()
            dialog.destroy()

        tk.Button(panel, text="Save settings", command=save, bg=self.RED, fg="white",
                  activebackground="#d95757", relief="flat", bd=0,
                  font=("Segoe UI", 10, "bold"), padx=16, pady=9).pack(fill="x", pady=(14, 0))

    def close(self):
        self.pause_timer()
        self.root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    app = PomodoroApp(window)
    window.mainloop()
