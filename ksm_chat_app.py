import base64
import http.server
import mimetypes
import os
import re
import socketserver
import sys
import threading
from pathlib import Path

import webview

PORT = 8765
HTML_NAME = "ksm_chat.html"
APP_TITLE = "KSM CHAT"
DOWNLOAD_DIR = Path.home() / "Downloads" / "KSM Chat"


def resource_dir():
    if getattr(sys, "frozen", False):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


class KsmApi:
    def pick_file(self):
        result = webview.windows[0].create_file_dialog(
            webview.OPEN_DIALOG,
            allow_multiple=False,
            file_types=(
                "All files (*.*)",
                "Images (*.png;*.jpg;*.jpeg;*.gif;*.webp;*.bmp)",
                "Documents (*.pdf;*.txt;*.doc;*.docx;*.xls;*.xlsx;*.ppt;*.pptx)",
                "Archives (*.zip;*.rar;*.7z)",
                "Audio (*.mp3;*.wav;*.ogg;*.webm;*.m4a)",
                "Video (*.mp4;*.avi;*.mov;*.mkv)",
            ),
        )
        if not result:
            return None

        path = Path(result[0])
        if not path.is_file():
            return None

        mime, _ = mimetypes.guess_type(path.name)
        with open(path, "rb") as handle:
            raw = handle.read()

        return {
            "name": path.name,
            "type": mime or "application/octet-stream",
            "size": len(raw),
            "data": base64.b64encode(raw).decode("ascii"),
        }

    def pick_json_file(self):
        result = webview.windows[0].create_file_dialog(
            webview.OPEN_DIALOG,
            allow_multiple=False,
            file_types=("JSON (*.json)", "All files (*.*)"),
        )
        if not result:
            return None

        path = Path(result[0])
        if not path.is_file():
            return None

        return {"name": path.name, "text": path.read_text(encoding="utf-8")}

    def save_file(self, data, filename):
        try:
            if not data:
                return {"ok": False, "error": "Sem dados"}

            if isinstance(data, str) and data.startswith("data:"):
                if ";base64," in data:
                    data = data.split(";base64,", 1)[1]
                elif "," in data:
                    data = data.split(",", 1)[1]

            filename = re.sub(r'[<>:"/\\|?*]', "_", filename or "ficheiro").strip()
            if not filename:
                filename = "ficheiro"

            DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
            dest = DOWNLOAD_DIR / filename
            stem, suffix = dest.stem, dest.suffix
            counter = 1
            while dest.exists():
                dest = DOWNLOAD_DIR / f"{stem}_{counter}{suffix}"
                counter += 1

            dest.write_bytes(base64.b64decode(data))
            return {"ok": True, "path": str(dest)}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    def save_text(self, content, filename):
        try:
            filename = re.sub(r'[<>:"/\\|?*]', "_", filename or "export.txt").strip()
            DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
            dest = DOWNLOAD_DIR / filename
            dest.write_text(content, encoding="utf-8")
            return {"ok": True, "path": str(dest)}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    def get_download_folder(self):
        DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
        return str(DOWNLOAD_DIR)


def start_server(directory):
    os.chdir(directory)
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), QuietHandler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd


def main():
    base = resource_dir()
    html_path = os.path.join(base, HTML_NAME)
    if not os.path.isfile(html_path):
        import ctypes

        ctypes.windll.user32.MessageBoxW(
            0,
            f"Arquivo nao encontrado:\n{HTML_NAME}",
            APP_TITLE,
            0x10,
        )
        sys.exit(1)

    start_server(base)
    url = f"http://127.0.0.1:{PORT}/{HTML_NAME}"
    api = KsmApi()

    window = webview.create_window(
        APP_TITLE,
        url,
        width=430,
        height=900,
        min_size=(360, 640),
        resizable=True,
        text_select=True,
        js_api=api,
    )
    webview.start(gui="edgechromium")


if __name__ == "__main__":
    main()