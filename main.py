from config import load_config
from manager import FileManager, FileManagerError


HELP_TEXT = """\
Доступные команды:
  commands                 - эта справка
  list                     - показать содержимое текущей папки
  here                     - показать текущий путь
  enter <имя>              - войти в подпапку
  back                     - подняться на уровень вверх
  newdir <имя>             - создать папку
  deldir <имя>             - удалить папку (рекурсивно)
  newfile <имя>            - создать пустой файл
  put <имя> <текст>        - записать текст в файл (перезаписывает)
  show <имя>               - показать содержимое файла
  delfile <имя>            - удалить файл
  dupe <файл> <папка>      - скопировать файл в папку
  relocate <файл> <папка>  - переместить файл в папку
  retitle <старое> <новое> - переименовать файл
  quit                     - выход
"""


def require(args, n, usage):
    if len(args) < n:
        raise FileManagerError(f"Использование: {usage}")


def cmd_commands(fm, args):
    print(HELP_TEXT)


def cmd_list(fm, args):
    print(fm.list_dir())


def cmd_here(fm, args):
    print(fm.current_path())


def cmd_enter(fm, args):
    require(args, 1, "enter <имя>")
    fm.enter(args[0])
    print(f"Текущая папка: {fm.current_path()}")


def cmd_back(fm, args):
    fm.back()
    print(f"Текущая папка: {fm.current_path()}")


def cmd_newdir(fm, args):
    require(args, 1, "newdir <имя>")
    print(fm.make_dir(args[0]))


def cmd_deldir(fm, args):
    require(args, 1, "deldir <имя>")
    print(fm.remove_dir(args[0]))


def cmd_newfile(fm, args):
    require(args, 1, "newfile <имя>")
    print(fm.make_file(args[0]))


def cmd_put(fm, args):
    require(args, 2, "put <имя> <текст>")
    print(fm.write_file(args[0], args[1]))


def cmd_show(fm, args):
    require(args, 1, "show <имя>")
    print(" начало файла ")
    print(fm.read_file(args[0]))
    print(" конец файла  ")


def cmd_delfile(fm, args):
    require(args, 1, "delfile <имя>")
    print(fm.delete_file(args[0]))


def cmd_dupe(fm, args):
    require(args, 2, "dupe <файл> <папка>")
    print(fm.copy_file(args[0], args[1]))


def cmd_relocate(fm, args):
    require(args, 2, "relocate <файл> <папка>")
    print(fm.move_file(args[0], args[1]))


def cmd_retitle(fm, args):
    require(args, 2, "retitle <старое> <новое>")
    print(fm.rename_file(args[0], args[1]))


COMMANDS = {
    "commands": cmd_commands, "help": cmd_commands,
    "list": cmd_list, "here": cmd_here,
    "enter": cmd_enter, "back": cmd_back,
    "newdir": cmd_newdir, "deldir": cmd_deldir,
    "newfile": cmd_newfile,
    "put": cmd_put, "show": cmd_show, "delfile": cmd_delfile,
    "dupe": cmd_dupe, "relocate": cmd_relocate, "retitle": cmd_retitle,
}


def main():
    cfg = load_config()
    fm = FileManager(cfg.get("working_directory", "~/FileManagerWorkspace"))
    print(f"Файловый менеджер запущен. Рабочая папка: {fm.root}")
    print("Введите 'commands' для списка команд.\n")

    while True:
        try:
            raw = input(f"{fm.current_path()} > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nВыход.")
            break
        if not raw:
            continue
        parts = raw.split(maxsplit=2)   
        name, args = parts[0].lower(), parts[1:]
        if name in ("quit", "exit"):
            print("Выход.")
            break
        handler = COMMANDS.get(name)
        if handler is None:
            print(f"Неизвестная команда: '{name}'. Введите 'commands'.")
            continue
        try:
            handler(fm, args)
        except FileManagerError as e:
            print(f"Ошибка: {e}")
        except Exception as e:          
            print(f"Непредвиденная ошибка: {e}")


if __name__ == "__main__":
    main()