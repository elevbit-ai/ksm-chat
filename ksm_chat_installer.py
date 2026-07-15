import ctypes
import os
import shutil
import subprocess
import sys
from pathlib import Path

APP_NAME = "KSM Chat"
EXE_NAME = "KSM_Chat.exe"
INSTALL_DIR = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / APP_NAME


def resource_path(name):
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS) / name
    return Path(__file__).resolve().parent / name


def message_box(text, title=APP_NAME, icon=0x40):
    ctypes.windll.user32.MessageBoxW(0, text, title, icon)


def create_shortcut(target: Path, shortcut_path: Path):
    shortcut_path.parent.mkdir(parents=True, exist_ok=True)
    ps = (
        f'$s = (New-Object -ComObject WScript.Shell).CreateShortcut("{shortcut_path}"); '
        f'$s.TargetPath = "{target}"; '
        f'$s.WorkingDirectory = "{target.parent}"; '
        f'$s.Description = "{APP_NAME}"; '
        f'$s.Save()'
    )
    subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps],
        check=True,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )


def install():
    source_exe = resource_path(EXE_NAME)
    if not source_exe.is_file():
        message_box(
            f"Ficheiro de instalacao incompleto.\n{EXE_NAME} nao encontrado.",
            icon=0x10,
        )
        return 1

    INSTALL_DIR.mkdir(parents=True, exist_ok=True)
    dest_exe = INSTALL_DIR / EXE_NAME
    shutil.copy2(source_exe, dest_exe)

    desktop = Path.home() / "Desktop" / f"{APP_NAME}.lnk"
    start_menu = (
        Path(os.environ.get("APPDATA", ""))
        / "Microsoft"
        / "Windows"
        / "Start Menu"
        / "Programs"
        / f"{APP_NAME}.lnk"
    )

    create_shortcut(dest_exe, desktop)
    create_shortcut(dest_exe, start_menu)

    message_box(
        f"Instalacao concluida!\n\n"
        f"Local: {dest_exe}\n\n"
        f"Atalhos criados no Ambiente de Trabalho e no Menu Iniciar.",
        title=f"{APP_NAME} - Instalador",
    )

    subprocess.Popen([str(dest_exe)], cwd=str(INSTALL_DIR))
    return 0


if __name__ == "__main__":
    sys.exit(install())