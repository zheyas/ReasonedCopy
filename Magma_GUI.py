# Magma_GUI.py
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from ttkthemes import ThemedTk
import os
from Magma import create_encrypted_zip, extract_encrypted_zip


def load_path():
    if os.path.exists("path.txt"):
        with open("../Downloads/ReasonedCopy/path.txt", "r") as f:
            return f.read().strip()
    return "Путь не найден"


def select_directory():
    directory_path = filedialog.askdirectory()
    if directory_path:
        with open("path.txt", "w") as f:
            f.write(directory_path)
        update_current_path_label(directory_path)


def update_current_path_label(path):
    path_label.config(text=f"Текущая папка:\n{path}")


def encrypt_and_archive(path, key):
    try:
        archive_name = create_encrypted_zip(path, key)
        messagebox.showinfo("Успех", f"Файлы успешно зашифрованы и заархивированы в {archive_name}.")
    except Exception as e:
        messagebox.showerror("Ошибка", f"Не удалось зашифровать и архивировать файлы: {str(e)}")


def decrypt_files_with_key(archive_path, key):
    try:
        extract_encrypted_zip(archive_path, key)
        messagebox.showinfo("Успех", "Файлы успешно расшифрованы.")
    except Exception as e:
        messagebox.showerror("Ошибка", f"Не удалось расшифровать файлы: {str(e)}")


def on_encrypt_button_click():
    key = key_entry.get()
    if not key:
        messagebox.showwarning("Предупреждение", "Пожалуйста, введите ключ.")
        return

    if len(key) not in [16, 24, 32]:
        messagebox.showwarning("Предупреждение", "Ключ должен быть 16, 24 или 32 символов.")
        return

    path = load_path()
    if not path or path == "Путь не найден":
        messagebox.showwarning("Предупреждение", "Сначала выберите папку для шифрования.")
        return

    encrypt_and_archive(path, key)


def on_decrypt_button_click():
    key = key_entry.get()
    if not key:
        messagebox.showwarning("Предупреждение", "Пожалуйста, введите ключ.")
        return

    if len(key) not in [16, 24, 32]:
        messagebox.showwarning("Предупреждение", "Ключ должен быть 16, 24 или 32 символов.")
        return

    archive_path = filedialog.askopenfilename(title="Выберите зашифрованный архив",
                                              filetypes=[("ZIP файлы", "*.zip")])
    if not archive_path:
        messagebox.showwarning("Предупреждение", "Пожалуйста, выберите архив.")
        return

    decrypt_files_with_key(archive_path, key)


def start_gui():
    global key_entry, path_label

    root = ThemedTk(theme="breeze")
    root.title("Файловый менеджер")

    frame = ttk.Frame(root, padding=20)
    frame.grid(row=0, column=0, sticky=tk.NSEW)

    style = ttk.Style()
    style.configure('TLabel', font=('Helvetica', 12))
    style.configure('Red.TButton', font=('Helvetica', 10), foreground='black', background='red')

    ttk.Label(frame, text="Менеджер папок", font=('Helvetica', 16, 'bold')).grid(row=0, column=0, pady=10,
                                                                                 sticky=tk.NSEW)

    path_label = ttk.Label(frame, text=f"Текущая папка:\n{load_path()}", wraplength=400, justify="center")
    path_label.grid(row=1, column=0, pady=5, sticky=tk.NSEW)

    select_button = ttk.Button(frame, text="Выбрать папку", command=select_directory, style='Red.TButton')
    select_button.grid(row=2, column=0, pady=5, ipadx=20, ipady=5, sticky=tk.NSEW)

    ttk.Label(frame, text="Введите ключ шифрования:", font=('Helvetica', 12)).grid(row=3, column=0, pady=(10, 0),
                                                                                   sticky=tk.NSEW)

    key_entry = ttk.Entry(frame, font=('Helvetica', 12))
    key_entry.grid(row=4, column=0, pady=5, sticky=tk.NSEW)

    encrypt_button = ttk.Button(frame, text="Зашифровать и заархивировать", command=on_encrypt_button_click,
                                 style='Red.TButton')
    encrypt_button.grid(row=5, column=0, pady=5, ipadx=20, ipady=5, sticky=tk.NSEW)

    decrypt_button = ttk.Button(frame, text="Выбрать и расшифровать архив", command=on_decrypt_button_click,
                                 style='Red.TButton')
    decrypt_button.grid(row=6, column=0, pady=5, ipadx=20, ipady=5, sticky=tk.NSEW)

    frame.grid_columnconfigure(0, weight=1)
    frame.grid_rowconfigure(0, weight=1)

    root.mainloop()
