# YD_GUI.py
# -*- coding: utf-8 -*-
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from YD import upload_to_yandex_disk, download_latest_from_directory, get_directory_path, check_file_exists_on_disk, \
    delete_file_from_disk


def select_archive_directory():
    directory_path = filedialog.askdirectory(title="Выберите папку с архивом")
    if directory_path:
        with open("ypath.txt", "w", encoding="utf-8") as f:
            f.write(directory_path)
        messagebox.showinfo("Папка выбрана", f"Выбрана папка:\n{directory_path}")
        return directory_path
    return None


def get_archive_directory():
    try:
        with open("ypath.txt", "r", encoding="utf-8") as f:
            return f.read().strip()
    except FileNotFoundError:
        return None


def ask_overwrite_confirmation():
    """Спрашивает пользователя о перезаписи файла"""
    result = messagebox.askyesno(
        "Файл уже существует",
        "Файл 'encrypted_files.zip' уже существует на Яндекс.Диске.\n\n"
        "Хотите заменить его?\n\n"
        "✅ ДА - существующий файл будет удален и заменен новым\n"
        "❌ НЕТ - операция отменена"
    )
    return result


def handle_upload():
    try:
        # Получаем путь к выбранной пользователем директории для поиска архива
        directory_path = get_archive_directory()
        if not directory_path:
            messagebox.showerror("Ошибка", "Сначала выберите папку с архивом (encrypted_files.zip)!")
            return

        file_path = os.path.join(directory_path, "encrypted_files.zip")

        if not os.path.isfile(file_path):
            messagebox.showerror("Ошибка", f"Файл encrypted_files.zip не найден в выбранной папке: {directory_path}")
            return

        # Проверяем, существует ли файл на Яндекс.Диске
        file_exists = check_file_exists_on_disk()

        if file_exists:
            # Спрашиваем подтверждение на перезапись
            if not ask_overwrite_confirmation():
                messagebox.showinfo("Отменено", "Операция загрузки отменена.")
                return

            # Удаляем существующий файл
            try:
                delete_file_from_disk()
                messagebox.showinfo("Успех", "Старый файл удален с Яндекс.Диска.")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось удалить старый файл: {e}")
                return

        # Загружаем новый файл
        upload_to_yandex_disk(file_path, overwrite=True)
        messagebox.showinfo("Успех", "Файл успешно загружен на Яндекс.Диск.")

        # Удаляем локальный файл после успешной загрузки
        if os.path.exists(file_path):
            os.remove(file_path)
            messagebox.showinfo("Успех", "Локальный файл удален.")

    except FileExistsError as e:
        messagebox.showerror("Ошибка", str(e))
    except Exception as e:
        messagebox.showerror("Ошибка", f"Произошла ошибка при загрузке: {e}")


def handle_download():
    """Скачивает последний файл с Яндекс.Диска."""
    try:
        save_path = filedialog.asksaveasfilename(
            title="Выберите место для сохранения файла",
            defaultextension=".zip",
            filetypes=[("ZIP файлы", "*.zip")]
        )
        if not save_path:
            return

        # Проверяем, существует ли файл для скачивания
        if not check_file_exists_on_disk():
            messagebox.showerror("Ошибка", "Файл encrypted_files.zip не найден на Яндекс.Диске.")
            return

        download_latest_from_directory(save_path)
        messagebox.showinfo("Успех", f"Файл успешно скачан с Яндекс.Диска.\nСохранен как: {save_path}")

    except FileNotFoundError as e:
        messagebox.showerror("Ошибка", str(e))
    except Exception as e:
        messagebox.showerror("Ошибка", f"Произошла ошибка при скачивании: {e}")


def start_gui():
    """Запускает графический интерфейс."""
    root = tk.Tk()
    root.title("Менеджер Яндекс.Диска")

    style = ttk.Style(root)
    style.theme_use("clam")

    main_frame = ttk.Frame(root, padding="20")
    main_frame.grid(row=0, column=0, sticky=tk.NSEW)

    title_label = ttk.Label(main_frame, text="Менеджер Яндекс.Диска", font=("Helvetica", 14, "bold"))
    title_label.grid(row=0, column=0, pady=10, sticky=tk.NSEW)

    # Добавляем информацию о текущем состоянии
    status_label = ttk.Label(main_frame, text="", font=("Helvetica", 10))
    status_label.grid(row=1, column=0, pady=5, sticky=tk.NSEW)

    def update_status():
        """Обновляет статус наличия файла на диске"""
        if check_file_exists_on_disk():
            status_label.config(text="📁 Файл encrypted_files.zip есть на Яндекс.Диске", foreground="green")
        else:
            status_label.config(text="📭 Файла encrypted_files.zip нет на Яндекс.Диске", foreground="red")

    update_status()

    choose_dir_button = ttk.Button(main_frame, text="Выбрать папку с архивом",
                                   command=lambda: [select_archive_directory(), update_status()])
    choose_dir_button.grid(row=2, column=0, pady=7, ipady=5, sticky=tk.NSEW)

    upload_button = ttk.Button(main_frame, text="Отправить на Яндекс Диск",
                               command=lambda: [handle_upload(), update_status()])
    upload_button.grid(row=3, column=0, pady=7, ipady=5, sticky=tk.NSEW)

    download_button = ttk.Button(main_frame, text="Скачать последний файл", command=handle_download)
    download_button.grid(row=4, column=0, pady=7, ipady=5, sticky=tk.NSEW)

    # Кнопка для обновления статуса
    refresh_button = ttk.Button(main_frame, text="Обновить статус", command=update_status)
    refresh_button.grid(row=5, column=0, pady=7, ipady=5, sticky=tk.NSEW)

    main_frame.grid_columnconfigure(0, weight=1)

    root.geometry("300x300")
    root.resizable(False, False)

    root.mainloop()