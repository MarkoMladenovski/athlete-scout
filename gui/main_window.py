import customtkinter as ctk
from .dashboard import DashboardFrame
from .athletes_list import AthletesFrame
from .leaderboard import LeaderboardFrame
from .athlete_dialog import AthleteDialog

NAV_BUTTONS = [
    ("dashboard",   "📊  Dashboard"),
    ("athletes",    "👥  Athletes"),
    ("leaderboard", "🏅  Leaderboard"),
]

SIDEBAR_COLOR  = "#0f172a"
HEADER_COLOR   = "#1e293b"
ACCENT         = "#22d3ee"


class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("AthleteScout — Recruiter Dashboard")
        self.geometry("1280x800")
        self.minsize(1050, 650)
        self.configure(fg_color="#0f172a")

        self._active = "dashboard"
        self._nav_btns: dict = {}
        self._frames: dict  = {}

        self._build_layout()
        self._show("dashboard")

    # ── layout ────────────────────────────────────────────────────────────────

    def _build_layout(self):
        # header
        hdr = ctk.CTkFrame(self, height=56, corner_radius=0, fg_color=HEADER_COLOR)
        hdr.pack(fill="x", side="top")
        hdr.pack_propagate(False)

        ctk.CTkLabel(
            hdr, text="🏆  AthleteScout",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=ACCENT
        ).pack(side="left", padx=22, pady=10)

        ctk.CTkLabel(
            hdr, text="Professional Recruitment Platform",
            font=ctk.CTkFont(size=11),
            text_color="#94a3b8"
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            hdr, text="＋  Add Athlete",
            width=140, height=34,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=ACCENT, text_color="#0f172a",
            hover_color="#67e8f9",
            command=self._open_add
        ).pack(side="right", padx=20, pady=10)

        # body = sidebar + content
        body = ctk.CTkFrame(self, corner_radius=0, fg_color="#0f172a")
        body.pack(fill="both", expand=True)

        # sidebar
        sidebar = ctk.CTkFrame(body, width=190, corner_radius=0, fg_color=SIDEBAR_COLOR)
        sidebar.pack(fill="y", side="left")
        sidebar.pack_propagate(False)

        ctk.CTkLabel(
            sidebar, text="NAVIGATION",
            font=ctk.CTkFont(size=9, weight="bold"),
            text_color="#475569"
        ).pack(anchor="w", padx=18, pady=(22, 6))

        for key, label in NAV_BUTTONS:
            btn = ctk.CTkButton(
                sidebar, text=label, anchor="w",
                width=165, height=38,
                corner_radius=8,
                font=ctk.CTkFont(size=13),
                fg_color="transparent",
                text_color="#cbd5e1",
                hover_color="#1e293b",
                command=lambda k=key: self._show(k)
            )
            btn.pack(padx=12, pady=3)
            self._nav_btns[key] = btn

        # content area
        self._content = ctk.CTkFrame(body, corner_radius=0, fg_color="#111827")
        self._content.pack(fill="both", expand=True, side="left")

        # pre-build all frames
        self._frames["dashboard"]   = DashboardFrame(self._content, self)
        self._frames["athletes"]    = AthletesFrame(self._content, self)
        self._frames["leaderboard"] = LeaderboardFrame(self._content, self)

    # ── navigation ────────────────────────────────────────────────────────────

    def _show(self, key: str):
        for k, frame in self._frames.items():
            if k == key:
                frame.pack(fill="both", expand=True)
                frame.refresh()
            else:
                frame.pack_forget()

        for k, btn in self._nav_btns.items():
            if k == key:
                btn.configure(fg_color="#1e3a5f", text_color=ACCENT)
            else:
                btn.configure(fg_color="transparent", text_color="#cbd5e1")

        self._active = key

    # ── add athlete ───────────────────────────────────────────────────────────

    def _open_add(self):
        AthleteDialog(self, on_save=self.refresh_all)

    def refresh_all(self):
        for frame in self._frames.values():
            frame.refresh()
