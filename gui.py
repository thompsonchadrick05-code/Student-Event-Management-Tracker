"""
UTech Student Event & Inventory Management System - Graphical Interface

A Tkinter front end for the console program in "project (1).py".
All validation rules and the CSV load/save logic are reused from that file,
so the GUI and the console version read and write the same data files.

Run with:  python gui.py
"""

import contextlib
import importlib.util
import io
import os
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

# ---------------------------------------------------------------------
# Load the core program (its file name has a space, so a normal import won't work)
# ---------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))


def _find_core_file() -> str:
    """Find the console program next to this file, whatever it was saved as
    (e.g. "project (1).py", "project.py"). It is the .py file that defines EVENTS_FILE."""
    this_file = os.path.abspath(__file__)
    preferred = ["project (1).py", "project.py"]
    others = sorted(f for f in os.listdir(HERE) if f.lower().endswith(".py") and f not in preferred)
    for name in preferred + others:
        path = os.path.join(HERE, name)
        if not os.path.isfile(path) or os.path.abspath(path) == this_file:
            continue
        try:
            with open(path, encoding="utf-8", errors="ignore") as fh:
                if "EVENTS_FILE" in fh.read():
                    return path
        except OSError:
            pass
    raise SystemExit(
        "Could not find the main program file (e.g. 'project (1).py').\n"
        f"Put it in the same folder as this GUI file:\n  {HERE}"
    )


_spec = importlib.util.spec_from_file_location("event_core", _find_core_file())
core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(core)

EVENTS_PATH = os.path.join(HERE, core.EVENTS_FILE)
INVENTORY_PATH = os.path.join(HERE, core.INVENTORY_FILE)

# Colours
BG = "#f4f6fb"
PRIMARY = "#1f3a68"
ACCENT = "#f2a900"
OK_GREEN = "#1e7b34"
BAD_RED = "#b3261e"
MUTED = "#6b7280"


def capture_output(func, *args, **kwargs) -> str:
    """Run a core function and return what it printed."""
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        func(*args, **kwargs)
    return buffer.getvalue()


# =====================================================================
# Reusable form dialog
# =====================================================================
class FormDialog(tk.Toplevel):
    """Modal dialog with labelled entry fields.

    fields:   list of (key, label, initial value, hint text)
    validate: function(values) -> error message or None. It may also
              convert values in place (e.g. text -> int).
    After closing, .result holds the values dict, or None if cancelled.
    """

    def __init__(self, parent, title, fields, validate):
        super().__init__(parent)
        self.title(title)
        self.configure(bg=BG)
        self.transient(parent)
        self.resizable(False, False)
        self.result = None
        self._validate = validate
        self._vars = {}

        frame = ttk.Frame(self, padding=18)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text=title, style="Heading.TLabel").grid(row=0, column=0, columnspan=2,
                                                                   sticky="w", pady=(0, 10))
        row = 1
        first_entry = None
        for key, label, initial, hint in fields:
            ttk.Label(frame, text=label).grid(row=row, column=0, sticky="w", pady=(6, 0))
            var = tk.StringVar(value="" if initial is None else str(initial))
            entry = ttk.Entry(frame, textvariable=var, width=38)
            entry.grid(row=row, column=1, sticky="ew", padx=(10, 0), pady=(6, 0))
            first_entry = first_entry or entry
            self._vars[key] = var
            row += 1
            if hint:
                ttk.Label(frame, text=hint, style="Hint.TLabel").grid(row=row, column=1, sticky="w",
                                                                     padx=(10, 0))
                row += 1

        self._error = ttk.Label(frame, text="", style="Error.TLabel", wraplength=360)
        self._error.grid(row=row, column=0, columnspan=2, sticky="w", pady=(10, 0))

        buttons = ttk.Frame(frame)
        buttons.grid(row=row + 1, column=0, columnspan=2, sticky="e", pady=(12, 0))
        ttk.Button(buttons, text="Cancel", command=self.destroy).pack(side="right")
        ttk.Button(buttons, text="Save", style="Accent.TButton", command=self._ok).pack(side="right", padx=(0, 8))

        self.bind("<Return>", lambda _e: self._ok())
        self.bind("<Escape>", lambda _e: self.destroy())
        center_over(self, parent)
        if first_entry:
            first_entry.focus_set()
        self.grab_set()
        self.wait_window()

    def _ok(self):
        values = {key: " ".join(var.get().split()) for key, var in self._vars.items()}
        error = self._validate(values)
        if error:
            self._error.config(text=error)
            return
        self.result = values
        self.destroy()


def center_over(window, parent):
    """Place a window in the middle of its parent."""
    window.update_idletasks()
    px, py = parent.winfo_rootx(), parent.winfo_rooty()
    pw, ph = parent.winfo_width(), parent.winfo_height()
    w, h = window.winfo_reqwidth(), window.winfo_reqheight()
    window.geometry(f"+{px + max(0, (pw - w) // 2)}+{py + max(0, (ph - h) // 3)}")


def parse_int(text, low, high, label):
    """Return (number, None) or (None, error message)."""
    if not text.isdigit():
        return None, f"{label} must be a whole number."
    num = int(text)
    if not low <= num <= high:
        return None, f"{label} must be between {low} and {high}."
    return num, None


def make_tree(parent, columns, height=12, selectmode="browse"):
    """Treeview with a vertical scrollbar. columns: list of (key, heading, width, anchor)."""
    holder = ttk.Frame(parent)
    tree = ttk.Treeview(holder, columns=[c[0] for c in columns], show="headings",
                        height=height, selectmode=selectmode)
    for key, heading, width, anchor in columns:
        tree.heading(key, text=heading)
        tree.column(key, width=width, anchor=anchor, stretch=True)
    scroll = ttk.Scrollbar(holder, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scroll.set)
    tree.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")
    tree.tag_configure(core.STATUS_PRESENT, foreground=OK_GREEN)
    tree.tag_configure(core.STATUS_ABSENT, foreground=BAD_RED)
    tree.tag_configure(core.STATUS_NOT_RECORDED, foreground=MUTED)
    tree.tag_configure("full", foreground=BAD_RED)
    tree.tag_configure("low", foreground="#a15c00")
    tree.tag_configure("out", foreground=BAD_RED)
    return holder, tree


# =====================================================================
# Main application
# =====================================================================
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("UTech Event & Inventory Management System")
        self.geometry("1000x640")
        self.minsize(860, 540)
        self.configure(bg=BG)
        self._setup_styles()

        self.events = {}
        self.inventory = {}
        self.dirty = False
        self.attempts = 0

        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self._show_login()

    # ---------------- styles ----------------
    def _setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(".", background=BG, font=("Segoe UI", 10))
        style.configure("TFrame", background=BG)
        style.configure("Card.TFrame", background="white", relief="solid", borderwidth=1)
        style.configure("TLabel", background=BG)
        style.configure("Card.TLabel", background="white")
        style.configure("Title.TLabel", font=("Segoe UI", 18, "bold"), foreground=PRIMARY, background=BG)
        style.configure("CardTitle.TLabel", font=("Segoe UI", 16, "bold"), foreground=PRIMARY,
                        background="white")
        style.configure("Heading.TLabel", font=("Segoe UI", 12, "bold"), foreground=PRIMARY)
        style.configure("Hint.TLabel", font=("Segoe UI", 8), foreground=MUTED)
        style.configure("CardHint.TLabel", font=("Segoe UI", 9), foreground=MUTED, background="white")
        style.configure("Error.TLabel", foreground=BAD_RED)
        style.configure("CardError.TLabel", foreground=BAD_RED, background="white")
        style.configure("Status.TLabel", background=PRIMARY, foreground="white", padding=(10, 4))
        style.configure("Header.TFrame", background=PRIMARY)
        style.configure("Header.TLabel", background=PRIMARY, foreground="white",
                        font=("Segoe UI", 14, "bold"))
        style.configure("Accent.TButton", background=ACCENT, foreground="black", font=("Segoe UI", 10, "bold"))
        style.map("Accent.TButton", background=[("active", "#ffc233")])
        style.configure("TButton", padding=(10, 4))
        style.configure("Treeview", rowheight=26, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#dde3ef")
        style.configure("TNotebook", background=BG)
        style.configure("TNotebook.Tab", padding=(16, 6), font=("Segoe UI", 10, "bold"))
        style.map("TNotebook.Tab", background=[("selected", "white")], foreground=[("selected", PRIMARY)])
        style.configure("TLabelframe", background=BG)
        style.configure("TLabelframe.Label", background=BG, foreground=PRIMARY, font=("Segoe UI", 10, "bold"))

    # ---------------- login ----------------
    def _show_login(self):
        self.login_frame = ttk.Frame(self)
        self.login_frame.pack(fill="both", expand=True)

        card = ttk.Frame(self.login_frame, style="Card.TFrame", padding=30)
        card.place(relx=0.5, rely=0.45, anchor="center")
        ttk.Label(card, text="UTech Event & Inventory System", style="CardTitle.TLabel").pack(pady=(0, 4))
        ttk.Label(card, text="Administrator login", style="CardHint.TLabel").pack(pady=(0, 18))

        ttk.Label(card, text="Username", style="Card.TLabel").pack(anchor="w")
        self.user_var = tk.StringVar()
        user_entry = ttk.Entry(card, textvariable=self.user_var, width=32)
        user_entry.pack(pady=(2, 10))
        ttk.Label(card, text="Password", style="Card.TLabel").pack(anchor="w")
        self.pass_var = tk.StringVar()
        ttk.Entry(card, textvariable=self.pass_var, show="•", width=32).pack(pady=(2, 10))

        self.login_error = ttk.Label(card, text="", style="CardError.TLabel")
        self.login_error.pack(pady=(0, 6))
        self.login_btn = ttk.Button(card, text="Log in", style="Accent.TButton", command=self._try_login)
        self.login_btn.pack(fill="x")

        self.bind("<Return>", lambda _e: self._try_login())
        user_entry.focus_set()

    def _try_login(self):
        if self.attempts >= core.MAX_LOGIN_ATTEMPTS:
            return
        username, password = self.user_var.get().strip(), self.pass_var.get().strip()
        if not username or not password:
            self.login_error.config(text="Username and password are required.")
            return
        if username == core.ADMIN_USERNAME and password == core.ADMIN_PASSWORD:
            self.unbind("<Return>")
            self.login_frame.destroy()
            self._load()
            self._build_main()
            return
        self.attempts += 1
        remaining = core.MAX_LOGIN_ATTEMPTS - self.attempts
        if remaining <= 0:
            self.login_error.config(text="Too many failed attempts. Access denied.")
            self.login_btn.state(["disabled"])
            self.after(2000, self.destroy)
        else:
            self.login_error.config(text=f"Invalid username or password. Attempts left: {remaining}")
            self.pass_var.set("")

    # ---------------- data ----------------
    def _load(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            self.events, self.inventory = core.load_data(EVENTS_PATH, INVENTORY_PATH)
        if buffer.getvalue().strip():
            messagebox.showwarning("Loading data", buffer.getvalue().strip())

    def save(self, _event=None) -> bool:
        output = capture_output(core.save_data, self.events, self.inventory, EVENTS_PATH, INVENTORY_PATH)
        if "Error" in output:
            messagebox.showerror("Save failed", output.strip())
            return False
        self.dirty = False
        self.set_status("All changes saved.")
        return True

    def changed(self, message):
        """Call after any change to the data."""
        self.dirty = True
        self.set_status(message + "   •   Unsaved changes")
        self.refresh_all()

    def set_status(self, text):
        if hasattr(self, "status"):
            self.status.config(text=text)

    def on_close(self):
        if self.dirty:
            answer = messagebox.askyesnocancel("Save changes?", "Save your changes before exiting?")
            if answer is None:
                return
            if answer and not self.save():
                return
        self.destroy()

    # ---------------- main window ----------------
    def _build_main(self):
        menubar = tk.Menu(self)
        file_menu = tk.Menu(menubar, tearoff=False)
        file_menu.add_command(label="Save", accelerator="Ctrl+S", command=self.save)
        file_menu.add_separator()
        file_menu.add_command(label="Save & Exit", command=self.on_close)
        menubar.add_cascade(label="File", menu=file_menu)
        self.config(menu=menubar)
        self.bind_all("<Control-s>", self.save)

        header = ttk.Frame(self, style="Header.TFrame", padding=(16, 10))
        header.pack(fill="x")
        ttk.Label(header, text="Student Event & Inventory Management", style="Header.TLabel").pack(side="left")
        ttk.Button(header, text="Save", style="Accent.TButton", command=self.save).pack(side="right")

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=12, pady=10)
        self.tabs = [
            EventsTab(self.notebook, self),
            RegistrationTab(self.notebook, self),
            AttendanceTab(self.notebook, self),
            InventoryTab(self.notebook, self),
            ReportsTab(self.notebook, self),
        ]
        for tab in self.tabs:
            self.notebook.add(tab, text=tab.TITLE)
        self.notebook.bind("<<NotebookTabChanged>>", lambda _e: self.refresh_all())

        self.status = ttk.Label(self, text="Welcome, Administrator!", style="Status.TLabel", anchor="w")
        self.status.pack(fill="x", side="bottom")
        self.refresh_all()

    def refresh_all(self):
        for tab in getattr(self, "tabs", []):
            tab.refresh()

    # ---------------- helpers shared by tabs ----------------
    def event_choices(self):
        return [f"{eid} - {ev['name']}" for eid, ev in self.events.items()]

    def item_choices(self):
        return [f"{code} - {item['name']}" for code, item in self.inventory.items()]

    @staticmethod
    def code_from_choice(text):
        return text.split(" - ", 1)[0].strip().upper() if text else ""


def sync_combo(combo, var, choices):
    """Update a combobox's options while keeping the current choice if still valid."""
    combo["values"] = choices
    current = var.get()
    if current not in choices:
        prefix = App.code_from_choice(current)
        match = next((c for c in choices if App.code_from_choice(c) == prefix), None)
        var.set(match or (choices[0] if choices else ""))


# =====================================================================
# Tab: Events
# =====================================================================
class EventsTab(ttk.Frame):
    TITLE = "Events"

    def __init__(self, parent, app):
        super().__init__(parent, padding=12)
        self.app = app

        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 8))
        ttk.Label(bar, text="Search:").pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.refresh())
        ttk.Entry(bar, textvariable=self.search_var, width=30).pack(side="left", padx=(6, 16))
        ttk.Button(bar, text="New Event", style="Accent.TButton", command=self.create).pack(side="left")
        ttk.Button(bar, text="Edit", command=self.edit).pack(side="left", padx=4)
        ttk.Button(bar, text="Delete", command=self.delete).pack(side="left")
        ttk.Button(bar, text="View Details", command=self.details).pack(side="left", padx=4)

        holder, self.tree = make_tree(self, [
            ("id", "Event ID", 90, "w"),
            ("name", "Name", 260, "w"),
            ("date", "Date", 100, "center"),
            ("registered", "Registered", 90, "center"),
            ("capacity", "Capacity", 80, "center"),
            ("spaces", "Spaces Left", 90, "center"),
        ])
        holder.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda _e: self.details())
        ttk.Label(self, text="Search matches the exact event ID, or part of the name or date. "
                             "Double-click an event to see its details.", style="Hint.TLabel").pack(anchor="w", pady=(6, 0))

    def refresh(self):
        term = self.search_var.get().strip().lower()
        self.tree.delete(*self.tree.get_children())
        for eid, ev in self.app.events.items():
            if term and not (term == eid.lower() or term in ev["name"].lower() or term in ev["date"].lower()):
                continue
            registered = len(ev["students"])
            spaces = ev["capacity"] - registered
            self.tree.insert("", "end", iid=eid, tags=("full",) if spaces <= 0 else (),
                             values=(eid, ev["name"], ev["date"], registered, ev["capacity"], spaces))

    def selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Select an event", "Please select an event in the list first.")
            return None
        return sel[0]

    def create(self):
        events = self.app.events

        def validate(v):
            v["id"] = v["id"].upper()
            if not core.is_valid_event_id(v["id"]):
                return "Event ID must be 2-5 letters followed by 1-5 digits (e.g., EVT101)."
            if v["id"] in events:
                return f"Event ID '{v['id']}' already exists."
            if not core.is_valid_event_name(v["name"]):
                return "Event name must be 3-60 characters, use letters/numbers, and include a letter."
            if not core.is_valid_event_date(v["date"]):
                return "Enter a real date as YYYY-MM-DD that is today or later."
            v["capacity"], err = parse_int(v["capacity"], 1, core.MAX_CAPACITY, "Registration limit")
            return err

        dlg = FormDialog(self, "Create New Event", [
            ("id", "Event ID", "", "e.g. EVT101"),
            ("name", "Event Name", "", None),
            ("date", "Event Date", "", "YYYY-MM-DD, today or later"),
            ("capacity", "Registration Limit", "", f"1 - {core.MAX_CAPACITY}"),
        ], validate)
        if dlg.result:
            r = dlg.result
            events[r["id"]] = {"name": r["name"], "date": r["date"], "capacity": r["capacity"],
                               "students": {}, "attendance": {}, "allocated_items": {}}
            self.app.changed(f"Event '{r['name']}' ({r['id']}) created with limit {r['capacity']}.")

    def edit(self):
        eid = self.selected()
        if not eid:
            return
        ev = self.app.events[eid]
        registered = len(ev["students"])
        lowest = max(1, registered)

        def validate(v):
            if not core.is_valid_event_name(v["name"]):
                return "Event name must be 3-60 characters, use letters/numbers, and include a letter."
            if v["date"] != ev["date"] and not core.is_valid_event_date(v["date"]):
                return "Enter a real date as YYYY-MM-DD that is today or later."
            v["capacity"], err = parse_int(v["capacity"], lowest, core.MAX_CAPACITY, "Capacity")
            if err:
                return f"{err} ({registered} students are already registered.)"
            return None

        dlg = FormDialog(self, f"Edit Event {eid}", [
            ("name", "Event Name", ev["name"], None),
            ("date", "Event Date", ev["date"], "YYYY-MM-DD"),
            ("capacity", "Capacity", ev["capacity"], f"{lowest} - {core.MAX_CAPACITY}"),
        ], validate)
        if dlg.result:
            ev.update(dlg.result)
            self.app.changed(f"Event '{eid}' updated.")

    def delete(self):
        eid = self.selected()
        if not eid:
            return
        ev = self.app.events[eid]
        if not messagebox.askyesno("Delete event", f"Are you sure you want to delete '{ev['name']}'?\n\n"
                                                   "Any allocated items will be returned to inventory."):
            return
        for code, qty in ev["allocated_items"].items():
            if code in self.app.inventory:
                item = self.app.inventory[code]
                item["available_qty"] = min(item["total_qty"], item["available_qty"] + qty)
        del self.app.events[eid]
        self.app.changed(f"Event '{eid}' deleted. Allocated items were returned to inventory.")

    def details(self):
        eid = self.selected()
        if eid:
            EventDetailsWindow(self, self.app, eid)


class EventDetailsWindow(tk.Toplevel):
    def __init__(self, parent, app, eid):
        super().__init__(parent)
        ev = app.events[eid]
        self.title(f"Event Details - {eid}")
        self.configure(bg=BG)
        self.geometry("620x560")
        self.transient(parent)

        registered = len(ev["students"])
        statuses = [ev["attendance"].get(sid, core.STATUS_NOT_RECORDED) for sid in ev["students"]]
        present = statuses.count(core.STATUS_PRESENT)
        absent = statuses.count(core.STATUS_ABSENT)
        recorded = present + absent
        rate = present / recorded * 100 if recorded else 0
        utilisation = registered / ev["capacity"] * 100 if ev["capacity"] else 0

        frame = ttk.Frame(self, padding=16)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text=f"{ev['name']}", style="Title.TLabel").pack(anchor="w")
        ttk.Label(frame, text=f"{eid}   •   {ev['date']}", foreground=MUTED).pack(anchor="w", pady=(0, 12))

        stats = ttk.Frame(frame)
        stats.pack(fill="x", pady=(0, 12))
        for i, (label, value) in enumerate([
            ("Registered", f"{registered}/{ev['capacity']}"),
            ("Spaces left", ev["capacity"] - registered),
            ("Utilisation", f"{utilisation:.1f}%"),
            ("Present", present),
            ("Absent", absent),
            ("Attendance", f"{rate:.1f}%"),
        ]):
            cell = ttk.Frame(stats, style="Card.TFrame", padding=(10, 6))
            cell.grid(row=0, column=i, sticky="nsew", padx=3)
            stats.columnconfigure(i, weight=1)
            ttk.Label(cell, text=str(value), style="Card.TLabel",
                      font=("Segoe UI", 13, "bold"), foreground=PRIMARY).pack()
            ttk.Label(cell, text=label, style="CardHint.TLabel").pack()

        ttk.Label(frame, text="Students", style="Heading.TLabel").pack(anchor="w")
        holder, tree = make_tree(frame, [
            ("id", "Student ID", 90, "w"), ("name", "Full Name", 170, "w"),
            ("email", "Email", 190, "w"), ("status", "Attendance", 100, "center"),
        ], height=7)
        holder.pack(fill="both", expand=True, pady=(4, 10))
        for sid, info in ev["students"].items():
            status = ev["attendance"].get(sid, core.STATUS_NOT_RECORDED)
            tree.insert("", "end", values=(sid, info["full_name"], info["email"], status), tags=(status,))

        ttk.Label(frame, text="Allocated Inventory", style="Heading.TLabel").pack(anchor="w")
        holder, items = make_tree(frame, [
            ("code", "Item Code", 100, "w"), ("name", "Item Name", 260, "w"), ("qty", "Quantity", 90, "center"),
        ], height=4)
        holder.pack(fill="both", expand=True, pady=(4, 10))
        for code, qty in ev["allocated_items"].items():
            name = app.inventory.get(code, {}).get("name", "(not found in inventory)")
            items.insert("", "end", values=(code, name, qty))

        ttk.Button(frame, text="Close", command=self.destroy).pack(anchor="e")
        center_over(self, parent.winfo_toplevel())


# =====================================================================
# Tab: Register Student
# =====================================================================
class RegistrationTab(ttk.Frame):
    TITLE = "Register Student"

    def __init__(self, parent, app):
        super().__init__(parent, padding=12)
        self.app = app

        form = ttk.LabelFrame(self, text="New Registration", padding=14)
        form.pack(side="left", fill="y", padx=(0, 12))

        ttk.Label(form, text="Event").grid(row=0, column=0, sticky="w")
        self.event_var = tk.StringVar()
        self.event_combo = ttk.Combobox(form, textvariable=self.event_var, state="readonly", width=34)
        self.event_combo.grid(row=1, column=0, sticky="ew", pady=(2, 4))
        self.event_combo.bind("<<ComboboxSelected>>", lambda _e: self.refresh())
        self.capacity_label = ttk.Label(form, text="", style="Hint.TLabel")
        self.capacity_label.grid(row=2, column=0, sticky="w", pady=(0, 10))

        self.vars = {}
        row = 3
        for key, label, hint in [
            ("id", "Student ID", "5-10 letters/digits, e.g. 2012345"),
            ("name", "Full Name", "First and last name"),
            ("email", "Email Address", "e.g. name@utech.edu.jm"),
        ]:
            ttk.Label(form, text=label).grid(row=row, column=0, sticky="w")
            var = tk.StringVar()
            ttk.Entry(form, textvariable=var, width=36).grid(row=row + 1, column=0, sticky="ew", pady=(2, 0))
            ttk.Label(form, text=hint, style="Hint.TLabel").grid(row=row + 2, column=0, sticky="w", pady=(0, 8))
            self.vars[key] = var
            row += 3

        self.error = ttk.Label(form, text="", style="Error.TLabel", wraplength=260)
        self.error.grid(row=row, column=0, sticky="w")
        self.register_btn = ttk.Button(form, text="Register Student", style="Accent.TButton", command=self.register)
        self.register_btn.grid(row=row + 1, column=0, sticky="ew", pady=(8, 0))

        right = ttk.Frame(self)
        right.pack(side="left", fill="both", expand=True)
        ttk.Label(right, text="Registered Students", style="Heading.TLabel").pack(anchor="w", pady=(0, 6))
        holder, self.tree = make_tree(right, [
            ("id", "Student ID", 100, "w"), ("name", "Full Name", 180, "w"), ("email", "Email", 220, "w"),
        ])
        holder.pack(fill="both", expand=True)

    def refresh(self):
        sync_combo(self.event_combo, self.event_var, self.app.event_choices())
        self.tree.delete(*self.tree.get_children())
        ev = self.app.events.get(self.app.code_from_choice(self.event_var.get()))
        if not ev:
            self.capacity_label.config(text="No events yet. Create one in the Events tab.")
            self.register_btn.state(["disabled"])
            return
        count, limit = len(ev["students"]), ev["capacity"]
        full = count >= limit
        self.capacity_label.config(text=f"Registered {count}/{limit}" + ("  —  FULL" if full else
                                                                          f"  —  {limit - count} spots left"))
        self.register_btn.state(["disabled"] if full else ["!disabled"])
        for sid, info in ev["students"].items():
            self.tree.insert("", "end", values=(sid, info["full_name"], info["email"]))

    def register(self):
        eid = self.app.code_from_choice(self.event_var.get())
        ev = self.app.events.get(eid)
        if not ev:
            self.error.config(text="Choose an event first.")
            return
        if len(ev["students"]) >= ev["capacity"]:
            self.error.config(text=f"Registration closed: '{ev['name']}' is at full capacity.")
            return
        sid = " ".join(self.vars["id"].get().split()).upper()
        name = " ".join(self.vars["name"].get().split())
        email = " ".join(self.vars["email"].get().split()).lower()

        if not core.is_valid_student_id(sid):
            err = "Student ID must be 5-10 letters/digits with at least one digit, no spaces or symbols."
        elif sid in ev["students"]:
            err = f"Student '{sid}' is already registered for '{ev['name']}'."
        elif not core.is_valid_full_name(name):
            err = "Enter first and last name using letters only (. ' - allowed), max 50 characters."
        elif not core.is_valid_email(email):
            err = "Invalid email format (example: name@utech.edu.jm)."
        else:
            err = ""
        self.error.config(text=err)
        if err:
            return

        ev["students"][sid] = {"full_name": name, "email": email}
        ev["attendance"][sid] = core.STATUS_NOT_RECORDED
        for var in self.vars.values():
            var.set("")
        spots_left = ev["capacity"] - len(ev["students"])
        self.app.changed(f"Registered '{name}' ({sid}) for '{ev['name']}'. Spots remaining: {spots_left}.")


# =====================================================================
# Tab: Attendance
# =====================================================================
class AttendanceTab(ttk.Frame):
    TITLE = "Attendance"

    def __init__(self, parent, app):
        super().__init__(parent, padding=12)
        self.app = app

        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 8))
        ttk.Label(bar, text="Event:").pack(side="left")
        self.event_var = tk.StringVar()
        self.event_combo = ttk.Combobox(bar, textvariable=self.event_var, state="readonly", width=40)
        self.event_combo.pack(side="left", padx=(6, 16))
        self.event_combo.bind("<<ComboboxSelected>>", lambda _e: self.refresh())
        self.summary = ttk.Label(bar, text="", foreground=MUTED)
        self.summary.pack(side="left")

        holder, self.tree = make_tree(self, [
            ("id", "Student ID", 110, "w"), ("name", "Full Name", 260, "w"), ("status", "Status", 140, "center"),
        ], selectmode="extended")
        holder.pack(fill="both", expand=True)

        actions = ttk.Frame(self)
        actions.pack(fill="x", pady=(8, 0))
        ttk.Label(actions, text="Mark selected students as:").pack(side="left", padx=(0, 8))
        for status in core.VALID_STATUSES:
            ttk.Button(actions, text=status, command=lambda s=status: self.mark(s)).pack(side="left", padx=2)
        ttk.Label(actions, text="Tip: Ctrl/Shift-click to select several students.",
                  style="Hint.TLabel").pack(side="right")

    def current_event(self):
        return self.app.events.get(self.app.code_from_choice(self.event_var.get()))

    def refresh(self):
        sync_combo(self.event_combo, self.event_var, self.app.event_choices())
        selected = set(self.tree.selection())
        self.tree.delete(*self.tree.get_children())
        ev = self.current_event()
        if not ev:
            self.summary.config(text="No events yet.")
            return
        statuses = []
        for sid, info in ev["students"].items():
            status = ev["attendance"].get(sid, core.STATUS_NOT_RECORDED)
            statuses.append(status)
            self.tree.insert("", "end", iid=sid, values=(sid, info["full_name"], status), tags=(status,))
        self.tree.selection_set([s for s in selected if self.tree.exists(s)])
        if not ev["students"]:
            self.summary.config(text="No students registered for this event.")
        else:
            self.summary.config(text=f"Present: {statuses.count(core.STATUS_PRESENT)}   "
                                     f"Absent: {statuses.count(core.STATUS_ABSENT)}   "
                                     f"Not Recorded: {statuses.count(core.STATUS_NOT_RECORDED)}")

    def mark(self, status):
        ev = self.current_event()
        sel = self.tree.selection()
        if not ev or not sel:
            messagebox.showinfo("Select students", "Select one or more students in the list first.")
            return
        for sid in sel:
            ev["attendance"][sid] = status
        self.app.changed(f"Attendance set to {status} for {len(sel)} student(s).")


# =====================================================================
# Tab: Inventory
# =====================================================================
class InventoryTab(ttk.Frame):
    TITLE = "Inventory"

    def __init__(self, parent, app):
        super().__init__(parent, padding=12)
        self.app = app

        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 8))
        ttk.Button(bar, text="Add Item", style="Accent.TButton", command=self.add_item).pack(side="left")
        ttk.Button(bar, text="Restock", command=self.restock).pack(side="left", padx=4)
        ttk.Button(bar, text="Edit Total Quantity", command=self.edit_quantity).pack(side="left")

        holder, self.tree = make_tree(self, [
            ("code", "Code", 80, "w"), ("name", "Item Name", 200, "w"), ("category", "Category", 120, "w"),
            ("total", "Total", 70, "center"), ("allocated", "Allocated", 80, "center"),
            ("available", "Available", 80, "center"), ("status", "Status", 110, "center"),
        ], height=10)
        holder.pack(fill="both", expand=True)

        alloc = ttk.LabelFrame(self, text="Allocate / Return Event Inventory", padding=12)
        alloc.pack(fill="x", pady=(10, 0))
        ttk.Label(alloc, text="Event").grid(row=0, column=0, sticky="w")
        self.event_var = tk.StringVar()
        self.event_combo = ttk.Combobox(alloc, textvariable=self.event_var, state="readonly", width=32)
        self.event_combo.grid(row=1, column=0, padx=(0, 10))
        ttk.Label(alloc, text="Item").grid(row=0, column=1, sticky="w")
        self.item_var = tk.StringVar()
        self.item_combo = ttk.Combobox(alloc, textvariable=self.item_var, state="readonly", width=28)
        self.item_combo.grid(row=1, column=1, padx=(0, 10))
        ttk.Label(alloc, text="Quantity").grid(row=0, column=2, sticky="w")
        self.qty_var = tk.StringVar(value="1")
        ttk.Spinbox(alloc, from_=1, to=core.MAX_ITEM_QTY, textvariable=self.qty_var, width=8).grid(
            row=1, column=2, padx=(0, 10))
        ttk.Button(alloc, text="Allocate", style="Accent.TButton", command=lambda: self.move(True)).grid(
            row=1, column=3, padx=(0, 4))
        ttk.Button(alloc, text="Return", command=lambda: self.move(False)).grid(row=1, column=4)
        self.alloc_info = ttk.Label(alloc, text="", style="Hint.TLabel")
        self.alloc_info.grid(row=2, column=0, columnspan=5, sticky="w", pady=(6, 0))
        for combo in (self.event_combo, self.item_combo):
            combo.bind("<<ComboboxSelected>>", lambda _e: self.update_alloc_info())

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        for code, item in self.app.inventory.items():
            avail = item["available_qty"]
            status, tag = ("OUT OF STOCK", "out") if avail == 0 else (("LOW STOCK", "low") if avail <= 2 else ("OK", ""))
            self.tree.insert("", "end", iid=code, tags=(tag,), values=(
                code, item["name"], item["category"], item["total_qty"],
                item["total_qty"] - avail, avail, status))
        sync_combo(self.event_combo, self.event_var, self.app.event_choices())
        sync_combo(self.item_combo, self.item_var, self.app.item_choices())
        self.update_alloc_info()

    def update_alloc_info(self):
        ev = self.app.events.get(self.app.code_from_choice(self.event_var.get()))
        code = self.app.code_from_choice(self.item_var.get())
        item = self.app.inventory.get(code)
        if ev and item:
            self.alloc_info.config(text=f"In stock: {item['available_qty']}   •   "
                                        f"Allocated to this event: {ev['allocated_items'].get(code, 0)}")
        else:
            self.alloc_info.config(text="Create at least one event and one item to allocate inventory.")

    def selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Select an item", "Please select an item in the list first.")
            return None
        return sel[0]

    def add_item(self):
        inventory = self.app.inventory

        def validate(v):
            v["code"] = v["code"].upper()
            if not core.is_valid_item_code(v["code"]):
                return "Item code must be 2-6 letters followed by 1-4 digits (e.g., MIC01)."
            if v["code"] in inventory:
                return f"Item '{v['code']}' already exists. Use Restock to add more units."
            if not core.is_valid_item_name(v["name"]):
                return "Item name must be 2-40 characters, use letters/numbers, and include a letter."
            if not core.is_valid_category(v["category"]):
                return "Category must be 2-30 characters and contain letters only (spaces, & / - allowed)."
            v["qty"], err = parse_int(v["qty"], 1, core.MAX_ITEM_QTY, "Quantity")
            return err

        dlg = FormDialog(self, "Add Inventory Item", [
            ("code", "Item Code", "", "e.g. MIC01, TENT02"),
            ("name", "Item Name", "", None),
            ("category", "Category", "", "e.g. Audio, Seating, Signage"),
            ("qty", "Total Quantity", "", f"1 - {core.MAX_ITEM_QTY}"),
        ], validate)
        if dlg.result:
            r = dlg.result
            inventory[r["code"]] = {"name": r["name"], "category": r["category"],
                                    "total_qty": r["qty"], "available_qty": r["qty"]}
            self.app.changed(f"Added item '{r['name']}' ({r['code']}) with {r['qty']} unit(s).")

    def restock(self):
        code = self.selected()
        if not code:
            return
        item = self.app.inventory[code]
        room = core.MAX_ITEM_QTY - item["total_qty"]
        if room <= 0:
            messagebox.showerror("Restock", f"'{item['name']}' is already at the maximum of {core.MAX_ITEM_QTY} units.")
            return
        qty = simpledialog.askinteger("Restock", f"Units of '{item['name']}' to add (1-{room}):",
                                      parent=self, minvalue=1, maxvalue=room)
        if qty:
            item["total_qty"] += qty
            item["available_qty"] += qty
            self.app.changed(f"Restocked {qty} unit(s) of '{item['name']}'.")

    def edit_quantity(self):
        code = self.selected()
        if not code:
            return
        item = self.app.inventory[code]
        allocated = item["total_qty"] - item["available_qty"]
        new_total = simpledialog.askinteger(
            "Edit Total Quantity",
            f"{item['name']} ({code})\nCurrently allocated to events: {allocated}\n\n"
            f"New total quantity ({allocated}-{core.MAX_ITEM_QTY}):",
            parent=self, initialvalue=item["total_qty"], minvalue=allocated, maxvalue=core.MAX_ITEM_QTY)
        if new_total is not None:
            item["total_qty"] = new_total
            item["available_qty"] = new_total - allocated
            self.app.changed(f"'{item['name']}' total quantity set to {new_total}.")

    def move(self, allocate):
        eid = self.app.code_from_choice(self.event_var.get())
        code = self.app.code_from_choice(self.item_var.get())
        ev, item = self.app.events.get(eid), self.app.inventory.get(code)
        if not ev or not item:
            messagebox.showinfo("Allocate / Return", "Choose an event and an item first.")
            return
        current = ev["allocated_items"].get(code, 0)
        limit = item["available_qty"] if allocate else current
        if limit <= 0:
            msg = (f"No available stock for '{item['name']}'." if allocate
                   else f"'{ev['name']}' has no '{item['name']}' allocated.")
            messagebox.showerror("Allocate / Return", msg)
            return
        qty, err = parse_int(self.qty_var.get().strip(), 1, limit, "Quantity")
        if err:
            messagebox.showerror("Allocate / Return", err)
            return
        if allocate:
            item["available_qty"] -= qty
            ev["allocated_items"][code] = current + qty
            self.app.changed(f"Allocated {qty} x '{item['name']}' to '{ev['name']}'.")
        else:
            if current - qty == 0:
                del ev["allocated_items"][code]
            else:
                ev["allocated_items"][code] = current - qty
            item["available_qty"] = min(item["total_qty"], item["available_qty"] + qty)
            self.app.changed(f"Returned {qty} x '{item['name']}' from '{ev['name']}'.")


# =====================================================================
# Tab: Reports
# =====================================================================
class ReportsTab(ttk.Frame):
    TITLE = "Reports"

    def __init__(self, parent, app):
        super().__init__(parent, padding=12)
        self.app = app
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 8))
        ttk.Label(bar, text="Events, Attendance & Inventory Report", style="Heading.TLabel").pack(side="left")
        ttk.Button(bar, text="Refresh", command=self.refresh).pack(side="right")

        holder = ttk.Frame(self)
        holder.pack(fill="both", expand=True)
        self.text = tk.Text(holder, wrap="word", font=("Consolas", 10), relief="solid", borderwidth=1,
                            padx=12, pady=10)
        scroll = ttk.Scrollbar(holder, command=self.text.yview)
        self.text.configure(yscrollcommand=scroll.set)
        self.text.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.text.tag_configure("heading", foreground=PRIMARY, font=("Consolas", 11, "bold"))

    def refresh(self):
        report = capture_output(core.view_reports, self.app.events, self.app.inventory)
        self.text.config(state="normal")
        self.text.delete("1.0", "end")
        for line in report.strip("\n").splitlines():
            self.text.insert("end", line + "\n", ("heading",) if line.startswith("===") else ())
        self.text.config(state="disabled")


if __name__ == "__main__":
    App().mainloop()
