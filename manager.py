import os
import shutil
from pathlib import Path


class FileManagerError(Exception):
    """Ошибка файлового менеджера (некорректный путь, отсутствует файл и т.п.)."""


class FileManager:
    def __init__(self, root: str):
        self.root = Path(root).expanduser().resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.current = self.root

    def _resolve(self, name: str) -> Path:
        """Преобразует имя в абсолютный путь и проверяет, что он внутри корня."""
        candidate = (self.current / name).resolve()
        try:
            candidate.relative_to(self.root)
        except ValueError:
            raise FileManagerError("Выход за пределы рабочей папки запрещён")
        return candidate

    def list_dir(self) -> str:
        entries = sorted(
            self.current.iterdir(),
            key=lambda p: (p.is_file(), p.name.lower()),
        )
        if not entries:
            return "(папка пуста)"
        lines = []
        for e in entries:
            if e.is_dir():
                lines.append(f"[DIR ]           {e.name}")
            else:
                lines.append(f"[FILE] {e.stat().st_size:>8} B  {e.name}")
        return "\n".join(lines)

    def current_path(self) -> str:
        rel = self.current.relative_to(self.root)
        if str(rel) == ".":
            return "/"
        return "/" + str(rel).replace(os.sep, "/")

    def enter(self, name: str) -> None:
        target = self._resolve(name)
        if not target.exists():
            raise FileManagerError(f"Папка '{name}' не найдена")
        if not target.is_dir():
            raise FileManagerError(f"'{name}' не является папкой")
        self.current = target

    def back(self) -> None:
        if self.current == self.root:
            raise FileManagerError("Вы уже в корневой папке")
        self.current = self.current.parent

    def make_dir(self, name: str) -> str:
        target = self._resolve(name)
        if target.exists():
            raise FileManagerError(f"'{name}' уже существует")
        target.mkdir(parents=True)
        return f"Папка '{name}' создана"

    def remove_dir(self, name: str) -> str:
        target = self._resolve(name)
        if not target.exists():
            raise FileManagerError(f"Папка '{name}' не найдена")
        if not target.is_dir():
            raise FileManagerError(f"'{name}' не является папкой")
        if target == self.root:
            raise FileManagerError("Нельзя удалить корневую папку")
        shutil.rmtree(target)
        return f"Папка '{name}' удалена (рекурсивно)"

    def make_file(self, name: str) -> str:
        target = self._resolve(name)
        if target.exists():
            raise FileManagerError(f"'{name}' уже существует")
        if not target.parent.is_dir():
            raise FileManagerError(f"Папка для '{name}' не существует")
        target.touch()
        return f"Файл '{name}' создан"

    def write_file(self, name: str, text: str) -> str:
        target = self._resolve(name)
        if target.is_dir():
            raise FileManagerError(f"'{name}' является папкой")
        if not target.parent.is_dir():
            raise FileManagerError(f"Папка для '{name}' не существует")
        with open(target, "w", encoding="utf-8") as f:
            f.write(text)
        return f"Записано в '{name}' ({len(text)} симв.)"

    def read_file(self, name: str) -> str:
        target = self._resolve(name)
        if not target.exists():
            raise FileManagerError(f"Файл '{name}' не найден")
        if not target.is_file():
            raise FileManagerError(f"'{name}' не является файлом")
        with open(target, "r", encoding="utf-8", errors="replace") as f:
            return f.read()

    def delete_file(self, name: str) -> str:
        target = self._resolve(name)
        if not target.exists():
            raise FileManagerError(f"Файл '{name}' не найден")
        if not target.is_file():
            raise FileManagerError(f"'{name}' не является файлом")
        target.unlink()
        return f"Файл '{name}' удалён"

    def copy_file(self, src: str, dst_dir: str) -> str:
        source = self._resolve(src)
        if not source.is_file():
            raise FileManagerError(f"Файл '{src}' не найден")
        dest = self._resolve(dst_dir)
        if not dest.is_dir():
            raise FileManagerError(f"Папка '{dst_dir}' не найдена")
        shutil.copy2(source, dest / source.name)
        return f"'{src}' скопирован в '{dst_dir}'"

    def move_file(self, src: str, dst_dir: str) -> str:
        source = self._resolve(src)
        if not source.is_file():
            raise FileManagerError(f"Файл '{src}' не найден")
        dest = self._resolve(dst_dir)
        if not dest.is_dir():
            raise FileManagerError(f"Папка '{dst_dir}' не найдена")
        shutil.move(str(source), str(dest / source.name))
        return f"'{src}' перемещён в '{dst_dir}'"

    def rename_file(self, old: str, new: str) -> str:
        source = self._resolve(old)
        if not source.is_file():
            raise FileManagerError(f"Файл '{old}' не найден")
        target = self._resolve(new)
        if target.exists():
            raise FileManagerError(f"'{new}' уже существует")
        if not target.parent.is_dir():
            raise FileManagerError(f"Папка для '{new}' не существует")
        source.rename(target)
        return f"'{old}' переименован в '{new}'"