from tkinter import font as tkfont
import tkinter as tk
import Magma_GUI
import YD_GUI

def start_magma():
    Magma_GUI.start_gui()

def start_yd():
    YD_GUI.start_gui()

def open_readme():
    # Создаем отдельное окно
    readme_win = tk.Toplevel()
    readme_win.title("README.md")
    readme_win.geometry("600x500")
    readme_win.configure(bg="#fdfcfb")

    # Добавляем прокручиваемое текстовое поле
    text_widget = tk.Text(readme_win, wrap="word", font=("Courier", 11), bg="#fcfcfc")
    text_widget.pack(fill="both", expand=True, padx=10, pady=10, side="left")

    scrollbar = tk.Scrollbar(readme_win, command=text_widget.yview)
    scrollbar.pack(side="right", fill="y")
    text_widget.config(yscrollcommand=scrollbar.set)

    try:
        with open("README.md", "r", encoding="utf-8") as f:
            content = f.read()
        text_widget.insert("1.0", content)
    except Exception as e:
        text_widget.insert("1.0", f"Ошибка открытия README.md:\n{e}")
    text_widget.config(state="disabled")  # Только для чтения

def create_main_window():
    root = tk.Tk()
    root.title("Выбор приложения")
    root.geometry("300x260")
    root.configure(bg="#fdfcfb")

    default_font = tkfont.Font(family="Helvetica", size=12, weight="bold")

    title_label = tk.Label(root, text="Выберите действие", bg="#fdfcfb", font=("Helvetica", 16, "bold"))
    title_label.pack(pady=20)

    magma_button = tk.Button(
        root, text="Магма",
        command=start_magma,
        font=default_font,
        bg="#fdfcfb", fg="#000000",  # Светлый фон, черный текст
        padx=10, pady=5,
        activebackground="#ececec", activeforeground="#000000"
    )
    magma_button.pack(pady=10)

    yd_button = tk.Button(
        root, text="Яндекс Диск",
        command=start_yd,
        font=default_font,
        bg="#fdfcfb", fg="#000000",  # Светлый фон, черный текст
        padx=10, pady=5,
        activebackground="#ececec", activeforeground="#000000"
    )
    yd_button.pack(pady=10)

    readme_button = tk.Button(
        root, text="О программе",
        command=open_readme,
        font=default_font,
        bg="#fdfcfb", fg="#000000",  # Светлый фон, черный текст
        padx=10, pady=5,
        activebackground="#ececec", activeforeground="#000000"
    )
    readme_button.pack(pady=10)

    root.mainloop()

if __name__ == "__main__":
    create_main_window()
