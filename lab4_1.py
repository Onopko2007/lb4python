import os
import sys
import struct

# Структура ID3v1 согласно Таблице 2: 
# 3s (TAG), 30s (title), 30s (artist), 30s (album), 4s (year), 28s (comment), 1s (zero), 1s (track), 1s (genre)
ID3_FORMAT = "3s30s30s30s4s28sBBB"
TAG_SIZE = 128

def parse_mp3_tags(directory, default_genre=None, show_dump=False):
    if not os.path.isdir(directory):
        print(f"Ошибка: Директория '{directory}' не найдена.")
        return

    mp3_files = [f for f in os.listdir(directory) if f.lower().endswith('.mp3')]
    if not mp3_files:
        print("В указанной директории файлы .mp3 не обнаружены.")
        return

    for idx, filename in enumerate(mp3_files, 1):
        file_path = os.path.join(directory, filename)
        try:
            with open(file_path, 'r+b') as f:
                # Читаем последние 128 байт
                f.seek(-TAG_SIZE, os.SEEK_END)
                tag_bytes = f.read(TAG_SIZE)
                
                # Проверяем сигнатуру заголовка
                if len(tag_bytes) == TAG_SIZE and tag_bytes[:3] == b'TAG':
                    fields = list(struct.unpack(ID3_FORMAT, tag_bytes))
                    has_tag = True
                else:
                    # Если тега нет, инициализируем пустую структуру
                    fields = [b'TAG', b'', b'', b'', b'', b'', 0, 0, 255]
                    has_tag = False

                header, title, artist, album, year, comment, zero, track, genre = fields

                # Декодируем строки (используем cp1251 для СНГ тегов или latin-1)
                s_artist = artist.strip(b'\x00').decode('cp1251', errors='replace').strip() or "Unknown Artist"
                s_title = title.strip(b'\x00').decode('cp1251', errors='replace').strip() or filename
                s_album = album.strip(b'\x00').decode('cp1251', errors='replace').strip() or "Unknown Album"

                print(f"\nФайл: {filename}")
                print(f"[{s_artist}] [{s_title}] [{s_album}]")

                # Вывод 16-ричного дампа при наличии ключа
                if show_dump and has_tag:
                    print("HEX Dump:")
                    for i in range(0, TAG_SIZE, 16):
                        chunk = tag_bytes[i:i+16]
                        hex_str = " ".join(f"{b:02X}" for b in chunk)
                        print(f"  {i:03d}: {hex_str}")

                # Корректировка/инъекция тегов
                modified = False
                # Проставляем номер трека, если байт zero == 0, а сам трек равен 0
                if zero == 0 and track == 0:
                    track = idx & 0xFF
                    modified = True
                # Проставляем жанр, если он равен 255 и передан дефолтный жанр
                if genre == 255 and default_genre is not None:
                    genre = default_genre & 0xFF
                    modified = True

                if modified:
                    fields[7] = track
                    fields[8] = genre
                    fields[6] = 0 # гарантируем zero-byte = 0
                    new_tag_bytes = struct.pack(ID3_FORMAT, *fields)
                    
                    if has_tag:
                        f.seek(-TAG_SIZE, os.SEEK_END)
                    else:
                        f.seek(0, os.SEEK_END) # Дописываем в конец, если тега не было
                    f.write(new_tag_bytes)
                    print(f"-> Теги обновлены: трек №{track}, код жанра {genre}")

        except Exception as e:
            print(f"Ошибка при обработке файла {filename}: {e}")

if __name__ == "__main__":
    # Параметры вызова: script.py <путь_к_папке> [код_жанра] [-d]
    if len(sys.argv) < 2:
        print("Использование: python script.py <директория_с_mp3> [код_жанра] [-d]")
        sys.exit(1)

    dir_param = sys.argv[1]
    genre_param = None
    dump_param = False

    if "-d" in sys.argv:
        dump_param = True
        sys.argv.remove("-d")

    if len(sys.argv) > 2:
        try:
            genre_param = int(sys.argv[2])
        except ValueError:
            print("Код жанра должен быть числом (0-255).")

    parse_mp3_tags(dir_param, genre_param, dump_param)
