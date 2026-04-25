import customtkinter as ctk
from database import init_db
from gui.main_window import MainWindow

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

if __name__ == "__main__":
    init_db()
    app = MainWindow()
    app.mainloop()
