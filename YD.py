# YD.py
# -*- coding: utf-8 -*-
import yadisk
import os
from dotenv import load_dotenv

load_dotenv()

YANDEX_DISK_TOKEN = os.environ.get("YANDEX_DISK_TOKEN")
if YANDEX_DISK_TOKEN is None:
    raise RuntimeError("Токен Яндекс.Диска не найден в .env файле или переменной среды")

def get_directory_path():
    """Считывает путь из файла path.txt вне зависимости от его кодировки."""
    try:
        with open('path.txt', 'rb') as file:
            content = file.read()
            path = content.decode('utf-8', errors='ignore').strip()
            return path
    except FileNotFoundError:
        raise FileNotFoundError("Файл path.txt не найден.")

def upload_to_yandex_disk(file_path, overwrite=False):
    """Загружает файл на Яндекс.Диск в папку RC."""
    y = yadisk.YaDisk(token=YANDEX_DISK_TOKEN)

    # Путь к папке RC на Яндекс.Диске
    disk_path = f"disk:/RC/{os.path.basename(file_path)}"

    # Проверяем, существует ли папка RC на Яндекс.Диске, если нет - создаем
    if not y.exists("disk:/RC"):
        y.mkdir("disk:/RC")

    # Проверяем, существует ли файл на Яндекс.Диске
    if y.exists(disk_path):
        if not overwrite:
            raise FileExistsError(f"Файл {disk_path} уже существует на Яндекс.Диске")
        else:
            # Удаляем существующий файл перед загрузкой нового
            y.remove(disk_path, permanently=True)

    # Загружаем файл в папку RC
    y.upload(file_path, disk_path)

def download_latest_from_directory(save_path):
    """Скачивает последний файл из директории на Яндекс.Диске."""
    y = yadisk.YaDisk(token=YANDEX_DISK_TOKEN)

    # Папка RC на Яндекс.Диске
    disk_path = "disk:/RC"

    files = list(y.listdir(disk_path))
    if not files:
        raise FileNotFoundError(f"Папка {disk_path} на Яндекс.Диске пуста.")

    latest_file = max(files, key=lambda f: f['modified'])

    # Скачиваем файл
    y.download(latest_file['path'], save_path)

def upload_and_delete_zip():
    """Загружает файл на Яндекс.Диск и удаляет его после успешной загрузки."""
    # Путь к локальной директории, получаем из файла path.txt
    local_directory = get_directory_path()
    file_path = os.path.join(local_directory, "encrypted_files.zip")

    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"Файл encrypted_files.zip не существует в указанной директории: {local_directory}")

    upload_to_yandex_disk(file_path)

    if os.path.exists(file_path):
        os.remove(file_path)

def check_file_exists_on_disk():
    """Проверяет, существует ли файл encrypted_files.zip на Яндекс.Диске"""
    try:
        y = yadisk.YaDisk(token=YANDEX_DISK_TOKEN)
        disk_path = "disk:/RC/encrypted_files.zip"
        return y.exists(disk_path)
    except Exception:
        return False

def delete_file_from_disk():
    """Удаляет файл encrypted_files.zip с Яндекс.Диска"""
    try:
        y = yadisk.YaDisk(token=YANDEX_DISK_TOKEN)
        disk_path = "disk:/RC/encrypted_files.zip"
        if y.exists(disk_path):
            y.remove(disk_path, permanently=True)
            return True
        return False
    except Exception as e:
        raise Exception(f"Ошибка при удалении файла: {str(e)}")