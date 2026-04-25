import customtkinter as ctk
from database import get_stats

STATUS_COLORS = {
    "Watching":       "#64748b",
    "Strong Prospect":"#3b82f6",
    "Hot Prospect":   "#f59e0b",
    "Next Big Thing": "#10b981",
    "Signed":         "#8b5cf6",
}


def _overall(a: dict) -> float:
    return round(a["score"] * 0.4 + a["impact"] * 0.3 + a["potential"] * 0.3, 1)


class DashboardFrame(ctk.CTkFrame):
    def __init__(self, parent, root):
        super().__init__(parent, corner_radius=0, fg_color="#111827")
        self.root = root

    def refresh(self):
        for w in self.winfo_children():
            w.destroy()
        stats = get_stats()
        self._build(stats)

    def _build(self, stats: dict):
        # ── title ──────────────────────────────────────────────────────────
        ctk.CTkLabel(
            self, text="Dashboard",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="white"
        ).pack(anchor="w", padx=28, pady=(22, 4))

        ctk.CTkLabel(
            self, text="Overview of your scouting activity",
            font=ctk.CTkFont(size=12),
            text_color="#94a3b8"
        ).pack(anchor="w", padx=28, pady=(0, 18))

        # ── stat cards ─────────────────────────────────────────────────────
        card_row = ctk.CTkFrame(self, fg_color="transparent")
        card_row.pack(fill="x", padx=24, pady=(0, 20))

        cards = [
            ("Total Athletes",    str(stats["total"]),          "#3b82f6", "👥"),
            ("Next Big Things",   str(stats["next_big_thing"]), "#10b981", "🌟"),
            ("Avg Performance",   f"{stats['avg_score']}",      "#f59e0b", "📈"),
            ("Top Sport",         stats["top_sport"],           "#8b5cf6", "🏅"),
        ]
        for i, (label, value, color, icon) in enumerate(cards):
            card_row.columnconfigure(i, weight=1)
            card = ctk.CTkFrame(card_row, corner_radius=12, fg_color="#1e293b", height=100)
            card.grid(row=0, column=i, padx=6, pady=0, sticky="ew")
            card.grid_propagate(False)

            ctk.CTkLabel(card, text=icon, font=ctk.CTkFont(size=22)).place(x=14, y=14)
            ctk.CTkLabel(
                card, text=value,
                font=ctk.CTkFont(size=26, weight="bold"),
                text_color=color
            ).place(x=14, y=42)
            ctk.CTkLabel(
                card, text=label,
                font=ctk.CTkFont(size=11),
                text_color="#94a3b8"
            ).place(x=14, y=74)

        # ── two-column lower section ────────────────────────────────────────
        lower = ctk.CTkFrame(self, fg_color="transparent")
        lower.pack(fill="both", expand=True, padx=24, pady=(0, 20))
        lower.columnconfigure(0, weight=3)
        lower.columnconfigure(1, weight=2)

        # recent additions
        left = ctk.CTkFrame(lower, corner_radius=12, fg_color="#1e293b")
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        ctk.CTkLabel(
            left, text="Recent Additions",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="white"
        ).pack(anchor="w", padx=16, pady=(14, 10))

        headers = ["Name", "Sport", "Age", "Overall", "Status"]
        widths  = [160, 110, 50, 80, 130]
        hrow = ctk.CTkFrame(left, fg_color="#0f172a", height=30)
        hrow.pack(fill="x", padx=10)
        hrow.pack_propagate(False)
        for h, w in zip(headers, widths):
            ctk.CTkLabel(
                hrow, text=h, width=w,
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color="#64748b", anchor="w"
            ).pack(side="left", padx=6)

        for a in stats["recent"]:
            overall = _overall(a)
            row = ctk.CTkFrame(left, fg_color="transparent", height=38)
            row.pack(fill="x", padx=10)
            row.pack_propagate(False)
            vals = [a["name"], a["sport"], str(a["age"]), str(overall)]
            for val, w in zip(vals, widths[:4]):
                ctk.CTkLabel(
                    row, text=val, width=w,
                    font=ctk.CTkFont(size=12),
                    text_color="#e2e8f0", anchor="w"
                ).pack(side="left", padx=6)
            color = STATUS_COLORS.get(a["status"], "#64748b")
            ctk.CTkLabel(
                row, text=a["status"], width=widths[4],
                font=ctk.CTkFont(size=11),
                text_color=color, anchor="w"
            ).pack(side="left", padx=6)

        # status legend
        right = ctk.CTkFrame(lower, corner_radius=12, fg_color="#1e293b")
        right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        ctk.CTkLabel(
            right, text="Status Guide",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="white"
        ).pack(anchor="w", padx=16, pady=(14, 10))

        descriptions = {
            "Watching":       "Just added. Being observed.",
            "Strong Prospect":"Showing clear potential.",
            "Hot Prospect":   "Very promising. High priority.",
            "Next Big Thing": "Elite prospect. Top of the list.",
            "Signed":         "Successfully recruited.",
        }
        for status, desc in descriptions.items():
            row = ctk.CTkFrame(right, fg_color="transparent", height=44)
            row.pack(fill="x", padx=12, pady=2)
            row.pack_propagate(False)
            color = STATUS_COLORS[status]
            ctk.CTkLabel(
                row, text="●", text_color=color,
                font=ctk.CTkFont(size=14)
            ).pack(side="left", padx=(4, 8))
            col = ctk.CTkFrame(row, fg_color="transparent")
            col.pack(side="left")
            ctk.CTkLabel(
                col, text=status,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=color, anchor="w"
            ).pack(anchor="w")
            ctk.CTkLabel(
                col, text=desc,
                font=ctk.CTkFont(size=10),
                text_color="#64748b", anchor="w"
            ).pack(anchor="w")
