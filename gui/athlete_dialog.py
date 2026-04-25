import customtkinter as ctk
from database import add_athlete, update_athlete, SPORTS, STATUSES

DIALOG_BG = "#1e293b"
FIELD_BG  = "#0f172a"


class AthleteDialog(ctk.CTkToplevel):
    def __init__(self, parent, on_save=None, athlete: dict = None):
        super().__init__(parent)
        self.on_save  = on_save
        self.athlete  = athlete
        self.is_edit  = athlete is not None

        self.title("Edit Athlete" if self.is_edit else "Add New Athlete")
        self.geometry("600x720")
        self.resizable(False, False)
        self.configure(fg_color=DIALOG_BG)
        self.grab_set()
        self.lift()

        self._build()
        if self.is_edit:
            self._populate()

    # ── build form ─────────────────────────────────────────────────────────

    def _build(self):
        ctk.CTkLabel(
            self,
            text="Edit Athlete" if self.is_edit else "New Athlete",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="white"
        ).pack(anchor="w", padx=24, pady=(20, 4))

        ctk.CTkLabel(
            self, text="Fill in the athlete's details below",
            font=ctk.CTkFont(size=11), text_color="#94a3b8"
        ).pack(anchor="w", padx=24, pady=(0, 14))

        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=16, pady=0)
        scroll.columnconfigure(0, weight=1)
        scroll.columnconfigure(1, weight=1)

        def field(parent, label, row, col=0, colspan=1, widget_factory=None):
            ctk.CTkLabel(
                parent, text=label,
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color="#94a3b8"
            ).grid(row=row*2, column=col, columnspan=colspan, sticky="w", padx=8, pady=(10,2))
            w = widget_factory(parent)
            w.grid(row=row*2+1, column=col, columnspan=colspan, sticky="ew", padx=8, pady=(0,2))
            return w

        # row 0 — name
        self.e_name = field(scroll, "Full Name *", 0, col=0, colspan=2,
            widget_factory=lambda p: ctk.CTkEntry(p, height=36, fg_color=FIELD_BG,
                border_color="#334155", placeholder_text="e.g. Marcus Johnson"))

        # row 1 — sport + position
        self.e_sport = field(scroll, "Sport *", 1, col=0,
            widget_factory=lambda p: ctk.CTkOptionMenu(p, values=SPORTS,
                height=36, fg_color=FIELD_BG, button_color="#1e3a5f",
                dropdown_fg_color="#1e293b"))

        self.e_position = field(scroll, "Position", 1, col=1,
            widget_factory=lambda p: ctk.CTkEntry(p, height=36, fg_color=FIELD_BG,
                border_color="#334155", placeholder_text="e.g. Striker"))

        # row 2 — age + nationality
        self.e_age = field(scroll, "Age", 2, col=0,
            widget_factory=lambda p: ctk.CTkEntry(p, height=36, fg_color=FIELD_BG,
                border_color="#334155", placeholder_text="e.g. 19"))

        self.e_nationality = field(scroll, "Nationality", 2, col=1,
            widget_factory=lambda p: ctk.CTkEntry(p, height=36, fg_color=FIELD_BG,
                border_color="#334155", placeholder_text="e.g. Brazil"))

        # row 3 — status
        self.e_status = field(scroll, "Status *", 3, col=0, colspan=2,
            widget_factory=lambda p: ctk.CTkOptionMenu(p, values=STATUSES,
                height=36, fg_color=FIELD_BG, button_color="#1e3a5f",
                dropdown_fg_color="#1e293b"))

        # ── score sliders ──────────────────────────────────────────────────
        ctk.CTkLabel(scroll, text="SCORES  (0 – 100)",
            font=ctk.CTkFont(size=9, weight="bold"),
            text_color="#475569"
        ).grid(row=9, column=0, columnspan=2, sticky="w", padx=8, pady=(18, 4))

        self.score_var     = ctk.DoubleVar(value=50)
        self.impact_var    = ctk.DoubleVar(value=50)
        self.potential_var = ctk.DoubleVar(value=50)

        self._slider_row(scroll, "Performance Score", self.score_var,     10, "#22d3ee")
        self._slider_row(scroll, "Market Impact",     self.impact_var,    12, "#f59e0b")
        self._slider_row(scroll, "Future Potential",  self.potential_var, 14, "#10b981")

        # ── recommendation ────────────────────────────────────────────────
        ctk.CTkLabel(scroll, text="Recommendation",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#94a3b8"
        ).grid(row=16, column=0, columnspan=2, sticky="w", padx=8, pady=(18, 2))

        self.e_recommendation = ctk.CTkTextbox(
            scroll, height=70, fg_color=FIELD_BG,
            border_color="#334155", border_width=1,
            font=ctk.CTkFont(size=12)
        )
        self.e_recommendation.grid(row=17, column=0, columnspan=2,
            sticky="ew", padx=8, pady=(0, 2))

        # ── notes ──────────────────────────────────────────────────────────
        ctk.CTkLabel(scroll, text="Notes",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#94a3b8"
        ).grid(row=18, column=0, columnspan=2, sticky="w", padx=8, pady=(10, 2))

        self.e_notes = ctk.CTkTextbox(
            scroll, height=60, fg_color=FIELD_BG,
            border_color="#334155", border_width=1,
            font=ctk.CTkFont(size=12)
        )
        self.e_notes.grid(row=19, column=0, columnspan=2,
            sticky="ew", padx=8, pady=(0, 16))

        # ── buttons ────────────────────────────────────────────────────────
        btn_row = ctk.CTkFrame(self, fg_color="transparent", height=60)
        btn_row.pack(fill="x", padx=16, pady=(6, 16))

        ctk.CTkButton(
            btn_row, text="Cancel", width=110,
            fg_color="#1e293b", hover_color="#334155",
            text_color="#94a3b8", command=self.destroy
        ).pack(side="right", padx=6)

        ctk.CTkButton(
            btn_row,
            text="Save Changes" if self.is_edit else "Add Athlete",
            width=150,
            fg_color="#22d3ee", text_color="#0f172a",
            hover_color="#67e8f9",
            font=ctk.CTkFont(weight="bold"),
            command=self._save
        ).pack(side="right", padx=6)

    def _slider_row(self, parent, label: str, var: ctk.DoubleVar, row: int, color: str):
        lbl = ctk.CTkLabel(parent, text=f"{label}:",
            font=ctk.CTkFont(size=11, weight="bold"), text_color="#94a3b8")
        lbl.grid(row=row, column=0, sticky="w", padx=8, pady=(8, 2))

        val_lbl = ctk.CTkLabel(parent, text=f"{int(var.get())}",
            font=ctk.CTkFont(size=13, weight="bold"), text_color=color, width=36)
        val_lbl.grid(row=row, column=1, sticky="e", padx=8)

        slider = ctk.CTkSlider(
            parent, variable=var, from_=0, to=100,
            progress_color=color, button_color=color,
            height=16,
            command=lambda v, l=val_lbl: l.configure(text=str(int(v)))
        )
        slider.grid(row=row+1, column=0, columnspan=2, sticky="ew", padx=8, pady=(0, 4))

    # ── populate (edit mode) ───────────────────────────────────────────────

    def _populate(self):
        a = self.athlete
        self.e_name.insert(0, a["name"])
        self.e_sport.set(a["sport"])
        self.e_position.insert(0, a["position"] or "")
        self.e_age.insert(0, str(a["age"]) if a["age"] else "")
        self.e_nationality.insert(0, a["nationality"] or "")
        self.e_status.set(a["status"])
        self.score_var.set(a["score"])
        self.impact_var.set(a["impact"])
        self.potential_var.set(a["potential"])
        if a["recommendation"]:
            self.e_recommendation.insert("1.0", a["recommendation"])
        if a["notes"]:
            self.e_notes.insert("1.0", a["notes"])

    # ── save ───────────────────────────────────────────────────────────────

    def _save(self):
        name = self.e_name.get().strip()
        if not name:
            self.e_name.configure(border_color="red")
            return

        data = {
            "name":           name,
            "sport":          self.e_sport.get(),
            "position":       self.e_position.get().strip(),
            "age":            int(self.e_age.get().strip() or 0),
            "nationality":    self.e_nationality.get().strip(),
            "score":          round(self.score_var.get(), 1),
            "impact":         round(self.impact_var.get(), 1),
            "potential":      round(self.potential_var.get(), 1),
            "status":         self.e_status.get(),
            "recommendation": self.e_recommendation.get("1.0", "end").strip(),
            "notes":          self.e_notes.get("1.0", "end").strip(),
        }

        if self.is_edit:
            update_athlete(self.athlete["id"], data)
        else:
            add_athlete(data)

        if self.on_save:
            self.on_save()
        self.destroy()
