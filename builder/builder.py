#!/usr/bin/env python3

import os
import subprocess
import shutil

# Список пакетов для установки через пукмана

PACMAN_PACKAGES = [
    # Ставим иксы
    "xorg-server",
    "xorg-xinit",
    "xorg-xsetroot",
    "xorg-xinput",

    # Ставим всякий кал
    "bspwm",
    "sxhkd",
    "dmenu",
    "picom", # cumпозитор
    "alacritty",
    "plank",
    "lemonbar",
    "flameshot",
    "acpi", # Нада для атабражения инфы про батарею

    # Утилиты и зависимости
    "git",
    "base-devel", # Для сборки AUR пакетов
    "python-pywal", # wal
    "feh",
    "flatpak",
]

# Пакеты для установки вирусов из аура
AUR_PACKAGES = [
    "nerd-fonts-fira-code"
]

# Дом пользователя
HOME_DIR = os.path.expanduser('~')

# Репо рут (Ужс)
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))

# Пути к исходным и целевым папкам
SOURCE_CONFIG_DIR = os.path.join(REPO_ROOT, ".config")
DEST_CONFIG_DIR = os.path.join(HOME_DIR, ".config")
SOURCE_WALLPAPERS_DIR = os.path.join(REPO_ROOT, "wallpapers")
DEST_WALLPAPERS_DIR = os.path.join(HOME_DIR, "wallpapers")

def run_command(command, as_sudo=False):
    if as_sudo:
        command.insert(0, "sudo")
    
    print(f"Выполняется: {' '.join(command)}")
    
    try:
        subprocess.run(command, check=True, text=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Ошибка при выполнении команды: {e}")
        exit(1)
    except FileNotFoundError:
        print(f"❌ Команда не найдена: {command[0]}. Убедитесь, что она установлена и доступна в PATH.")
        exit(1)

def install_pacman_packages():
    print("\nУстановка пакетов из репозиториев пукмана")
    run_command(["pacman", "-Sy"], as_sudo=True)
    command = ["pacman", "-S", "--noconfirm", "--needed"] + PACMAN_PACKAGES
    run_command(command, as_sudo=True)

def install_yay():
    if shutil.which("yay"):
        print("\nyay уже установлен")
        return

    print("\nУстановка AUR-хелпера (yay)")
    temp_dir = "/tmp/yay-install"
    if not os.path.exists(temp_dir):
        os.makedirs(temp_dir)

    run_command(["git", "clone", "https://aur.archlinux.org/yay.git", temp_dir])
    original_cwd = os.getcwd()
    os.chdir(temp_dir)
    run_command(["makepkg", "-si", "--noconfirm"])
    os.chdir(original_cwd)
    shutil.rmtree(temp_dir)

def install_aur_packages():
    print("\nУстановка вирусов из AUR (yay)")
    command = ["yay", "-S", "--noconfirm", "--needed"] + AUR_PACKAGES
    run_command(command)

def copy_configs():
    print("\nКопирование конфигурационных файлов")
    if not os.path.exists(SOURCE_CONFIG_DIR):
        print(f"Папка с конфигами не найдена: {SOURCE_CONFIG_DIR}")
        return

    print(f"Копирование из {SOURCE_CONFIG_DIR} в {DEST_CONFIG_DIR}...")
    
    for item in os.listdir(SOURCE_CONFIG_DIR):
        s = os.path.join(SOURCE_CONFIG_DIR, item)
        d = os.path.join(DEST_CONFIG_DIR, item)
        
        if os.path.isdir(s):
            shutil.copytree(s, d, dirs_exist_ok=True)
        else:
            shutil.copy2(s, d)

    if os.path.exists(SOURCE_WALLPAPERS_DIR):
        print(f"Копирование из {SOURCE_WALLPAPERS_DIR} в {DEST_WALLPAPERS_DIR}...")
        shutil.copytree(SOURCE_WALLPAPERS_DIR, DEST_WALLPAPERS_DIR, dirs_exist_ok=True)
    else:
        print(f"Папка wallpapers не найдена в репозитории. Пропускаю")
        os.makedirs(DEST_WALLPAPERS_DIR, exist_ok=True)

def set_permissions():
    print("\nУстановка прав на исполнение для скриптов")
    scripts = [
        os.path.join(DEST_CONFIG_DIR, "bspwm", "bspwmrc"),
        os.path.join(DEST_CONFIG_DIR, "bspwm", "scripts", "bar.sh"),
        os.path.join(DEST_CONFIG_DIR, "bspwm", "scripts", "random_wallpaper.sh"),
    ]

    for script_path in scripts:
        if os.path.exists(script_path):
            print(f"Установка прав 755 для {script_path}")
            os.chmod(script_path, 0o755)
        else:
            print(f"Скрипт не найден, пропуск: {script_path}")

def main():
    print("Начинаем установку сборки bspwm-dotfiles! 🚀")

    if os.geteuid() == 0:
        print("\nЭтот скрипт не следует запускать от имени root (через sudo)")
        print("Он запросит пароль для команд, требующих повышенных прав")
        exit(1)

    install_pacman_packages()
    install_yay()
    install_aur_packages()
    copy_configs()
    set_permissions()

    print("\n\nУстановка завершена!")
    print("\nЧто дальше то делать?")
    print("1. Добавь 'exec bspwm' в свой файл ~/.xinitrc")
    print("2. Выйди из текущей сессии и войди в bspwm, выполнив startx")
    print("3. Возможно, потребуется изменить имя тачпада в ~/.config/bspwm/bspwmrc (найди строку с xinput)")
    print("   Используй \"xinput list\" для поиска правильного имени твоего устройства")
    print("4. Если у тебя рвётся картинка перейди в REAMDE.md и почитай шо делать")

if __name__ == "__main__":
    main()