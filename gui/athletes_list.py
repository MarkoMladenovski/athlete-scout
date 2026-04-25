import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
from database import get_all_athletes, delete_athlete, SPORTS, STATUSES
from .athlete_dialog import AthleteDialog

STATUS_COLORS = {
    "Watching":        "#64748b",
    "Strong Prospect": "#3b82f6",
    "Hot Prospect":    "#f59e0b",
    "Next Big Thing":  "#10b981",
    "Signed":          "#8b5cf6",
}

COLUMNS = ("Name", "Sport", "Position", "Age", "Perf", "Impact", "Potential", "Overall", "Status")
COL_W   = (170,    100,     100,        50,    60,     65,       75,          65,        130)


def _overall(a: dict) -> float:
    return round(a["score"] * 0.4 + a["impact"] * 0.3 + a["potential"] * 0.3, 1)


def _style_tree():
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Scout.Treeview",
        background="#1e293b",
        foreground="#e2e8f0",
        fieldbackground="#1e293b",
        borderwidth=0,
        rowheight=36,
        font=("Segoe UI", 11),
    )
    style.configure("Scout.Treeview.Heading",
        background="#0f172a",
        foreground="#94a3b8",
        borderwidth=0,
        font=("Segoe UI", 10, "bold"),
    )
    style.map("Scout.Treeview",
        background=[("selected", "#1e3a5f")],
        foreground=[("selected", "#22d3ee")],
    )
    style.layout("Scout.Treeview", [("Scout.Treeview.treearea", {"sticky": "nswe"})])


class AthletesFrame(ctk.CTkFrame):
    def __init__(self, parent, root):
        super().__init__(parent, corner_radius=0, fg_color="#111827")
        self.root = root
        self._athletes: list = []
        _style_tree()
        self._build()

    def _build(self):
        # ── title ──────────────────────────────────────────────────────────
        ctk.CTkLabel(
            self, text="Athletes",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="white"
        ).pack(anchor="w", padx=28, pady=(22, 4))

        ctk.CTkLabel(
            self, text="Search, filter and manage your scouted athletes",
            font=ctk.CTkFont(size=12), text_color="#94a3b8"
        ).pack(anchor="w", padx=28, pady=(0, 14))

        # ── controls ───────────────────────────────────────────────────────
        ctrl = ctk.CTkFrame(self, fg_color="transparent")
        ctrl.pack(fill="x", padx=24, pady=(0, 10))

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.refresh())
        ctk.CTkEntry(
            ctrl, textvariable=self.search_var,
            placeholder_text="🔍  Search by name...",
            width=240, height=36,
            fg_color="#1e293b", border_color="#334155"
        ).pack(side="left", padx=(0, 10))

        self.sport_var = tk.StringVar(value="All")
        ctk.CTkOptionMenu(
            ctrl, variable=self.sport_var,
            values=["All"] + SPORTS,
            width=150, height=36,
            fg_color="#1e293b", button_color="#334155",
            dropdown_fg_color="#1e293b",
            command=lambda _: self.refresh()
        ).pack(side="left", padx=(0, 10))

        self.status_var = tk.StringVar(value="All")
        ctk.CTkOptionMenu(
            ctrl, variable=self.status_var,
            values=["All"] + STATUSES,
            width=160, height=36,
            fg_color="#1e293b", button_color="#334155",
            dropdown_fg_color="#1e293b",
            command=lambda _: self.refresh()
        ).pack(side="left")

        self.count_lbl = ctk.CTkLabel(
            ctrl, text="",
            font=ctk.CTkFont(size=11), text_color="#64748b"
        )
        self.count_lbl.pack(side="right", padx=4)

        # ── treeview ───────────────────────────────────────────────────────
        tree_frame = ctk.CTkFrame(self, corner_radius=10, fg_color="#1e293b")
        tree_frame.pack(fill="both", expand=True, padx=24, pady=(0, 20))

        vsb = ttk.Scrollbar(tree_frame, orient="vertical")
        vsb.pack(side="right", fill="y")

        self.tree = ttk.Treeview(
            tree_frame,
            columns=COLUMNS,
            show="headings",
            style="Scout.Treeview",
            yscrollcommand=vsb.set,
            selectmode="browse",
        )
        vsb.config(command=self.tree.yview)

        for col, w in zip(COLUMNS, COL_W):
            self.tree.heading(col, text=col,
                command=lambda c=col: self._sort(c))
            self.tree.column(col, width=w, minwidth=40, anchor="center")
        self.tree.column("Name", anchor="w")

        self.tree.pack(fill="both", expand=True, padx=4, pady=4)
        self.tree.bind("<Double-1>", self._on_double_click)
        self.tree.bind("<Delete>", lambda e: self._delete_selected())

        # ── action bar ─────────────────────────────────────────────────────
        act = ctk.CTkFrame(self, fg_color="transparent", height=40)
        act.pack(fill="x", padx=24, pady=(0, 10))

        ctk.CTkButton(
            act, text="✏️  Edit Selected",
            width=140, height=32,
            fg_color="#1e3a5f", hover_color="#1e4a7a",
            text_color="#22d3ee",
            command=self._edit_selected
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            act, text="🗑  Delete Selected",
            width=150, height=32,
            fg_color="#3f1f2a", hover_color="#5a2535",
            text_color="#f87171",
            command=self._delete_selected
        ).pack(side="left")

        ctk.CTkLabel(
            act, text="Double-click to edit · Delete key to remove",
            font=ctk.CTkFont(size=10), text_color="#475569"
        ).pack(side="right")

        self._sort_col = "Overall"
        self._sort_asc = False

    # ── data ───────────────────────────────────────────────────────────────

    def refresh(self):
        search = self.search_var.get() if hasattr(self, "search_var") else ""
        sport  = self.sport_var.get()  if hasattr(self, "sport_var")  else "All"
        status = self.status_var.get() if hasattr(self, "status_var") else "All"

        self._athletes = get_all_athletes(search, sport, status)
        self._populate_tree()

        if hasattr(self, "count_lbl"):
            self.count_lbl.configure(text=f"{len(self._athletes)} athlete(s) found")

    def _populate_tree(self):
        if not hasattr(self, "tree"):
            return
        for row in self.tree.get_children():
            self.tree.delete(row)

        for a in self._athletes:
            overall = _overall(a)
            self.tree.insert("", "end", iid=str(a["id"]), values=(
                a["name"], a["sport"], a["position"] or "—",
                a["age"] or "—",
                f"{a['score']:.0f}",
                f"{a['impact']:.0f}",
                f"{a['potential']:.0f}",
                f"{overall:.1f}",
                a["status"],
            ))

    def _sort(self, col: str):
        self._sort_asc = not self._sort_asc if self._sort_col == col else False
        self._sort_col = col

        key_map = {
            "Name": lambda a: a["name"],
            "Sport": lambda a: a["sport"],
            "Age": lambda a: a["age"] or 0,
            "Perf": lambda a: a["score"],
            "Impact": lambda a: a["impact"],
            "Potential": lambda a: a["potential"],
            "Overall": lambda a: _overall(a),
            "Status": lambda a: a["status"],
        }
        fn = key_map.get(col, lambda a: a["name"])
        self._athletes.sort(key=fn, reverse=not self._sort_asc)
        self._populate_tree()

    # ── actions ────────────────────────────────────────────────────────────

    def _selected_athlete(self):
        sel = self.tree.focus()
        if not sel:
            return None
        return next((a for a in self._athletes if str(a["id"]) == sel), None)

    def _on_double_click(self, _event):
        self._edit_selected()

    def _edit_selected(self):
        a = self._selected_athlete()
        if a:
            AthleteDialog(self.root, on_save=self.root.refresh_all, athlete=a)

    def _delete_selected(self):
        a = self._selected_athlete()
        if not a:
            return
        dialog = ctk.CTkInputDialog(
            text=f"Type DELETE to confirm removing {a['name']}:",
            title="Confirm Delete"
        )
        val = dialog.get_input()
        if val and val.strip().upper() == "DELETE":
            delete_athlete(a["id"])
            self.root.refresh_all()
