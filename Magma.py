# Magma.py
# -*- coding: utf-8 -*-
import os
import zipfile
import struct


class MagmaCipher:
    def __init__(self, key):
        if len(key) != 32:  # Магма требует 256-битный ключ (32 байта)
            raise ValueError(f"Ключ для Магма должен быть 32 байта (256 бит). Получено: {len(key)} байт")

        # Преобразуем ключ в bytes если это строка
        if isinstance(key, str):
            self.key = key.encode('utf-8')
        else:
            self.key = key

        self.block_size = 8  # 64-битные блоки для Магма

    def _pi(self):
        """S-блоки для Магма (ГОСТ 28147-89)"""
        return [
            [1, 7, 14, 13, 0, 5, 8, 3, 4, 15, 10, 6, 9, 12, 11, 2],
            [8, 14, 2, 5, 6, 9, 1, 12, 15, 4, 11, 0, 13, 10, 3, 7],
            [5, 13, 15, 6, 9, 2, 12, 10, 11, 7, 8, 1, 4, 3, 14, 0],
            [7, 15, 5, 10, 8, 1, 6, 13, 0, 9, 3, 14, 11, 4, 2, 12],
            [12, 8, 2, 1, 13, 4, 15, 6, 7, 0, 10, 5, 3, 14, 9, 11],
            [11, 3, 5, 8, 2, 15, 10, 13, 14, 1, 7, 4, 12, 9, 6, 0],
            [6, 8, 2, 3, 9, 10, 5, 12, 1, 14, 4, 7, 11, 13, 0, 15],
            [12, 4, 6, 2, 10, 5, 11, 9, 14, 8, 13, 7, 0, 3, 15, 1]
        ]

    def _t(self, data):
        """Преобразование T (применение S-блоков)"""
        result = 0
        s_blocks = self._pi()

        for i in range(8):
            # Извлекаем 4 бита (начинаем с младших)
            nibble = (data >> (4 * i)) & 0xF
            # Применяем S-блок
            transformed = s_blocks[7 - i][nibble]  # Важно: используем обратный порядок S-блоков
            # Записываем результат
            result |= (transformed << (4 * i))

        return result

    def _g(self, data, subkey):
        """Функция G (основная функция преобразования)"""
        temp = (data + subkey) & 0xFFFFFFFF
        temp = self._t(temp)
        # Циклический сдвиг на 11 бит влево
        temp = ((temp << 11) | (temp >> 21)) & 0xFFFFFFFF
        return temp

    def _generate_subkeys(self):
        """Генерация подключей"""
        # Разбиваем 256-битный ключ на 8 32-битных подключей
        subkeys = []
        for i in range(8):
            # Дополняем ключ если нужно
            key_part = self.key[i * 4:(i + 1) * 4]
            if len(key_part) < 4:
                key_part = key_part.ljust(4, b'\x00')
            subkey = struct.unpack('<I', key_part)[0]
            subkeys.append(subkey)

        # Для раундов 1-24 используем подключи K1-K8 три раза
        # Для раундов 25-32 используем подключи в обратном порядке K8-K1
        round_keys = []
        for round_num in range(32):
            if round_num < 24:
                subkey_idx = round_num % 8
            else:
                subkey_idx = 7 - (round_num % 8)
            round_keys.append(subkeys[subkey_idx])

        return round_keys

    def _encrypt_block(self, block):
        """Шифрование одного блока"""
        if len(block) != self.block_size:
            raise ValueError(f"Размер блока должен быть {self.block_size} байт")

        # Разбиваем блок на две 32-битные части
        left, right = struct.unpack('<II', block)
        subkeys = self._generate_subkeys()

        # 32 раунда преобразования
        for i in range(32):
            round_key = subkeys[i]
            f_result = self._g(right, round_key)
            new_left = right
            new_right = left ^ f_result
            left, right = new_left, new_right

        # Объединяем части (меняем местами после последнего раунда)
        return struct.pack('<II', left, right)

    def _decrypt_block(self, block):
        """Дешифрование одного блока"""
        if len(block) != self.block_size:
            raise ValueError(f"Размер блока должен быть {self.block_size} байт")

        # Разбиваем блок на две 32-битные части
        left, right = struct.unpack('<II', block)
        subkeys = self._generate_subkeys()

        # 32 раунда преобразования в обратном порядке
        for i in range(31, -1, -1):
            round_key = subkeys[i]
            f_result = self._g(left, round_key)
            new_right = left
            new_left = right ^ f_result
            left, right = new_left, new_right

        # Объединяем части
        return struct.pack('<II', left, right)

    def _pad(self, data):
        """Дополнение данных по PKCS7"""
        padding_length = self.block_size - (len(data) % self.block_size)
        if padding_length == 0:
            padding_length = self.block_size
        padding = bytes([padding_length] * padding_length)
        return data + padding

    def _unpad(self, data):
        """Удаление дополнения PKCS7"""
        if len(data) == 0:
            return data

        padding_length = data[-1]
        if padding_length > self.block_size:
            return data

        # Проверяем, что все байты padding одинаковы
        if data[-padding_length:] != bytes([padding_length] * padding_length):
            return data

        return data[:-padding_length]


class MagmaCBC:
    def __init__(self, key):
        self.magma = MagmaCipher(key)
        self.block_size = self.magma.block_size

    def encrypt(self, data, iv):
        """Шифрование в режиме CBC"""
        if len(iv) != self.block_size:
            raise ValueError(f"IV должен быть {self.block_size} байт, получено {len(iv)}")

        data = self.magma._pad(data)
        encrypted_blocks = b''
        previous_block = iv

        for i in range(0, len(data), self.block_size):
            block = data[i:i + self.block_size]
            # XOR с предыдущим зашифрованным блоком (или IV для первого блока)
            block = bytes(a ^ b for a, b in zip(block, previous_block))
            encrypted_block = self.magma._encrypt_block(block)
            encrypted_blocks += encrypted_block
            previous_block = encrypted_block

        return encrypted_blocks

    def decrypt(self, data, iv):
        """Дешифрование в режиме CBC"""
        if len(iv) != self.block_size:
            raise ValueError(f"IV должен быть {self.block_size} байт, получено {len(iv)}")

        if len(data) % self.block_size != 0:
            raise ValueError(f"Данные должны быть кратны {self.block_size} байт")

        decrypted_blocks = b''
        previous_block = iv

        for i in range(0, len(data), self.block_size):
            block = data[i:i + self.block_size]
            decrypted_block = self.magma._decrypt_block(block)
            # XOR с предыдущим зашифрованным блоком
            decrypted_block = bytes(a ^ b for a, b in zip(decrypted_block, previous_block))
            decrypted_blocks += decrypted_block
            previous_block = block

        return self.magma._unpad(decrypted_blocks)


def encrypt_file(file_path, key):
    """Шифрование файла с использованием Магма"""
    #print(f"Шифрование файла: {file_path}")

    # Проверяем ключ
    if len(key) != 32:
        raise ValueError(f"Ключ должен быть 32 символа. Получено: {len(key)}")

    # Генерируем случайный IV
    iv = os.urandom(8)

    cipher = MagmaCBC(key)

    with open(file_path, 'rb') as f:
        data = f.read()

    encrypted_data = cipher.encrypt(data, iv)

    encrypted_file_name = file_path + '.enc'
    with open(encrypted_file_name, 'wb') as f:
        f.write(iv + encrypted_data)

    #print(f"Файл зашифрован: {encrypted_file_name}")
    return encrypted_file_name


def decrypt_file(encrypted_file_path, key):
    """Дешифрование файла с использованием Магма"""
    #print(f"Дешифрование файла: {encrypted_file_path}")

    # Проверяем ключ
    if len(key) != 32:
        raise ValueError(f"Ключ должен быть 32 символа. Получено: {len(key)}")

    with open(encrypted_file_path, 'rb') as f:
        iv = f.read(8)
        encrypted_data = f.read()

    cipher = MagmaCBC(key)
    decrypted_data = cipher.decrypt(encrypted_data, iv)

    # Создаем имя для расшифрованного файла
    base_name = os.path.basename(encrypted_file_path)
    if base_name.endswith('.enc'):
        base_name = base_name[:-4]  # Убираем .enc

    decrypted_file_name = os.path.join(
        os.path.dirname(encrypted_file_path),
        "decrypted_" + base_name
    )

    with open(decrypted_file_name, 'wb') as f:
        f.write(decrypted_data)

    #print(f"Файл расшифрован: {decrypted_file_name}")
    return decrypted_file_name


def create_encrypted_zip(directory_path, key):
    """Создание зашифрованного архива"""
    #print(f"Создание зашифрованного архива для: {directory_path}")

    archive_name = os.path.join(directory_path, 'encrypted_files.zip')

    with zipfile.ZipFile(archive_name, 'w') as archive:
        for root, dirs, files in os.walk(directory_path):
            for file in files:
                file_path = os.path.join(root, file)

                # Исключение main.py и самого архива из добавляемых файлов
                if file == 'main.py' or file_path == archive_name:
                    continue

                #print(f"Шифрование файла: {file}")
                enc_file_path = encrypt_file(file_path, key)
                archive.write(enc_file_path, os.path.relpath(enc_file_path, directory_path))
                os.remove(enc_file_path)
                #print(f"Файл добавлен в архив: {file}")

    #print(f"Архив создан: {archive_name}")
    return archive_name


def extract_encrypted_zip(archive_path, key):
    """Извлечение и дешифрование архива"""
    #print(f"Извлечение и дешифрование архива: {archive_path}")

    directory = os.path.dirname(archive_path)

    with zipfile.ZipFile(archive_path, 'r') as archive:
        archive.extractall(directory)
        #print(f"Архив извлечен в: {directory}")

    decrypted_count = 0
    for file in os.listdir(directory):
        if file.endswith('.enc'):
            try:
                #print(f"Дешифрование файла: {file}")
                decrypt_file(os.path.join(directory, file), key)
                os.remove(os.path.join(directory, file))
                decrypted_count += 1
                #print(f"Файл расшифрован: {file}")
            except Exception as e:
                print(f"Ошибка при дешифровании {file}: {e}")

    #print(f"Успешно расшифровано файлов: {decrypted_count}")
    return directory