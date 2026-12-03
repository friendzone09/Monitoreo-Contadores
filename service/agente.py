import json, threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import time, getpass, socket, ctypes
import psutil, requests, win32gui, win32process

API = "http://localhost:8000/actividad"
TOKEN = "cambia-este-token"

url_actual = ""

class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]

def segundos_inactivo():
    info = LASTINPUTINFO()
    info.cbSize = ctypes.sizeof(info)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(info))
    return (ctypes.windll.kernel32.GetTickCount() - info.dwTime) / 1000

def ventana_activa():
    hwnd = win32gui.GetForegroundWindow()
    _, pid = win32process.GetWindowThreadProcessId(hwnd)
    try:
        app = psutil.Process(pid).name()
    except (psutil.Error, ValueError):
        app = "desconocido"
    return app, win32gui.GetWindowText(hwnd)

class Receptor(BaseHTTPRequestHandler):
    def do_POST(self):
        global url_actual
        if not self.headers.get("Origin", "").startswith("chrome-extension://"):
            self.send_response(403)
        else:
            try:
                largo = int(self.headers.get("Content-Length", 0))
                url_actual = json.loads(self.rfile.read(largo))["url"]
                self.send_response(204)
            except (ValueError, KeyError, TypeError):
                print("Petición inválida:", dict(self.headers))
                self.send_response(400)
        self.end_headers()
    
    def log_message(self, *args):
        pass
    
servidor = HTTPServer(("127.0.0.1", 8765), Receptor)
threading.Thread(target=servidor.serve_forever, daemon=True).start()

print("Monitor de actividad ACTIVO. Se registra la app y el título de la ventana.")

while True:
    app, titulo = ventana_activa()
    if app.lower() in ("chrome.exe","msedge.exe","brave.exe") and url_actual:
        app = url_actual
    datos = {"usuario": getpass.getuser(), "equipo": socket.gethostname(),
             "app": app, "titulo": titulo,
             "inactivo": segundos_inactivo() > 120}
    try:
        requests.post(API, json=datos, headers={"X-Token": TOKEN}, timeout=5)
    except requests.RequestException as e:
        print("Sin conexión:", e)
    time.sleep(5)