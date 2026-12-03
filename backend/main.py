import sqlite3
from datetime import datetime, timezone
from fastapi import FastAPI, Header, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel

TOKEN = "cambia-este-token"
app = FastAPI()
db = sqlite3.connect("actividad.db", check_same_thread=False)
db.execute("""CREATE TABLE IF NOT EXISTS actividad(
    id INTEGER PRIMARY KEY, fecha TEXT, usuario TEXT, equipo TEXT,
    app TEXT, titulo TEXT, inactivo INTEGER)""")
clientes: set[WebSocket] = set()

class Actividad(BaseModel):
    usuario: str
    equipo: str
    app: str
    titulo: str
    inactivo: bool

@app.post("/actividad")
async def recibir(a: Actividad, x_token: str = Header()):
    if x_token != TOKEN:
        raise HTTPException(401)
    fecha = datetime.now(timezone.utc).isoformat()
    db.execute("INSERT INTO actividad VALUES (NULL,?,?,?,?,?,?)",
               (fecha, a.usuario, a.equipo, a.app, a.titulo, a.inactivo))
    db.commit()
    for ws in list(clientes):
        try:
            await ws.send_json({"fecha": fecha, **a.model_dump()})
        except Exception:
            clientes.discard(ws)
    return {"ok": True}

@app.websocket("/ws")
async def panel(ws: WebSocket):
    await ws.accept()
    clientes.add(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        clientes.discard(ws)