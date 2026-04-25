import customtkinter as ctk
from database import get_all_athletes

STATUS_COLORS = {
    "Watching":        "#64748b",
    "Strong Prospect": "#3b82f6",
    "Hot Prospect":    "#f59e0b",
    "Next Big Thing":  "#10b981",
    "Signed":          "#8b5cf6",
}

MEDAL = {1: "🥇", 2: "🥈", 3: "🥉"}


def _overall(a: dict) -> float:
    return round(a["score"] * 0.4 + a["impact"] * 0.3 + a["potential"] * 0.3, 1)


class LeaderboardFrame(ctk.CTkFrame):
    def __init__(self, parent, root):
        super().__init__(parent, corner_radius=0, fg_color="#111827")
        self.root = root

    def refresh(self):
        for w in self.winfo_children():
            w.destroy()
        athletes = get_all_athletes()
        athletes.sort(key=_overall, reverse=True)
        self._build(athletes)

    def _build(self, athletes: list):
        ctk.CTkLabel(
            self, text="Leaderboard",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="white"
        ).pack(anchor="w", padx=28, pady=(22, 4))

        ctk.CTkLabel(
            self, text="Top athletes ranked by overall score  (Performance 40% · Impact 30% · Potential 30%)",
            font=ctk.CTkFont(size=12), text_color="#94a3b8"
        ).pack(anchor="w", padx=28, pady=(0, 18))

        if not athletes:
            ctk.CTkLabel(
                self, text="No athletes yet. Add some to see the leaderboard!",
                font=ctk.CTkFont(size=14), text_color="#475569"
            ).pack(pady=60)
            return

        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=24, pady=(0, 20))
        scroll.columnconfigure(0, weight=1)

        max_overall = _overall(athletes[0]) if athletes else 100

        for rank, a in enumerate(athletes, 1):
            overall = _overall(a)
            color   = STATUS_COLORS.get(a["status"], "#64748b")
            medal   = MEDAL.get(rank, f"#{rank}")
            is_top3 = rank <= 3

            card = ctk.CTkFrame(
                scroll,
                corner_radius=10,
                fg_color="#1e3a5f" if is_top3 else "#1e293b",
                height=80,
                border_width=1 if is_top3 else 0,
                border_color="#22d3ee" if rank == 1 else ("#94a3b8" if rank == 2 else "#f59e0b") if is_top3 else "transparent"
            )
            card.grid(row=rank-1, column=0, sticky="ew", pady=4)
            card.grid_propagate(False)
            card.columnconfigure(1, weight=1)

            # rank / medal
            ctk.CTkLabel(
                card, text=str(medal),
                font=ctk.CTkFont(size=20 if is_top3 else 14),
                width=54, anchor="center"
            ).grid(row=0, column=0, rowspan=2, padx=(12, 0), pady=10, sticky="ns")

            # name + meta
            info = ctk.CTkFrame(card, fg_color="transparent")
            info.grid(row=0, column=1, rowspan=2, sticky="nsw", padx=10, pady=10)

            ctk.CTkLabel(
                info, text=a["name"],
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="#f1f5f9" if is_top3 else "#e2e8f0",
                anchor="w"
            ).pack(anchor="w")

            meta_row = ctk.CTkFrame(info, fg_color="transparent")
            meta_row.pack(anchor="w", pady=(2, 0))

            ctk.CTkLabel(
                meta_row, text=f"{a['sport']}",
                font=ctk.CTkFont(size=11), text_color="#94a3b8"
            ).pack(side="left")

            if a["age"]:
                ctk.CTkLabel(
                    meta_row, text=f"  ·  Age {a['age']}",
                    font=ctk.CTkFont(size=11), text_color="#64748b"
                ).pack(side="left")

            if a["nationality"]:
                ctk.CTkLabel(
                    meta_row, text=f"  ·  {a['nationality']}",
                    font=ctk.CTkFont(size=11), text_color="#64748b"
                ).pack(side="left")

            # scores block
            scores = ctk.CTkFrame(card, fg_color="transparent")
            scores.grid(row=0, column=2, rowspan=2, sticky="ns", padx=(0, 10), pady=10)

            for label, val, col in [
                ("Perf",   a["score"],    "#22d3ee"),
                ("Impact", a["impact"],   "#f59e0b"),
                ("Pot",    a["potential"],"#10b981"),
            ]:
                s = ctk.CTkFrame(scores, fg_color="transparent")
                s.pack(side="left", padx=8)
                ctk.CTkLabel(s, text=f"{int(val)}",
                    font=ctk.CTkFont(size=15, weight="bold"),
                    text_color=col).pack()
                ctk.CTkLabel(s, text=label,
                    font=ctk.CTkFont(size=9),
                    text_color="#64748b").pack()

            # overall + bar
            right = ctk.CTkFrame(card, fg_color="transparent", width=160)
            right.grid(row=0, column=3, rowspan=2, sticky="ns", padx=(0, 16), pady=10)
            right.grid_propagate(False)

            ctk.CTkLabel(
                right, text=f"{overall}",
                font=ctk.CTkFont(size=22, weight="bold"),
                text_color="#22d3ee" if is_top3 else "white",
                anchor="e"
            ).pack(anchor="e")

            ctk.CTkLabel(
                right, text=a["status"],
                font=ctk.CTkFont(size=10),
                text_color=color, anchor="e"
            ).pack(anchor="e", pady=(2, 4))

            bar_bg = ctk.CTkFrame(right, height=6, corner_radius=3, fg_color="#334155")
            bar_bg.pack(fill="x", pady=(0, 2))
            fill_pct = (overall / max_overall) if max_overall > 0 else 0
            bar_bg.update_idletasks()
            bar_w = int(bar_bg.winfo_width() * fill_pct) or int(150 * fill_pct)
            if bar_w > 0:
                ctk.CTkFrame(
                    bar_bg, height=6, width=bar_w,
                    corner_radius=3,
                    fg_color="#22d3ee" if is_top3 else "#3b82f6"
                ).place(x=0, y=0)
