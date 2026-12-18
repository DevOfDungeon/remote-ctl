import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

import psutil
from fastapi import Depends, FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError

from . import protocol as p
from .auth import require_token, token_ok
from .backends import get_backend

from urllib.parse import urlparse


def origin_ok(origin: str | None, host: str) -> bool:
    if not origin:
        return True   # non-browser clients send no Origin; they still need the token
    return urlparse(origin).netloc == host


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.input = get_backend()
    yield
    app.state.input.close()


app = FastAPI(title="remote-ctl", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/stats", dependencies=[Depends(require_token)])
def stats():
    return {
        "cpu": psutil.cpu_percent(),
        "ram": psutil.virtual_memory().percent,
        "disk": psutil.disk_usage("/").percent,
    }


@app.websocket("/ws/input")
async def ws_input(ws: WebSocket):
    
    ip = ws.client.host if ws.client else "unknown"
    origin = ws.headers.get("origin")
    host = ws.headers.get("host", "")
    if not origin_ok(origin, host):
        log.warning("rejected origin %r (host %r) from %s", origin, host, ip)
        await ws.close(code=4403)
        return
    
    await ws.accept()
    try:
        first = await asyncio.wait_for(ws.receive_text(), timeout=5)
    except asyncio.TimeoutError:
        await ws.close(code=4408)
        return
    except WebSocketDisconnect:
        return
    if not token_ok(first):
        await ws.close(code=4401)
        return

    await ws.send_text("ok")
    dev = ws.app.state.input
    try:
        while True:
            raw = await ws.receive_text()
            try:
                msg = p.parse(raw)
            except ValidationError:
                continue
            match msg:
                case p.Move():
                    dev.move(msg.dx, msg.dy)
                case p.Scroll():
                    dev.scroll(msg.dx, msg.dy)
                case p.Click():
                    dev.click(msg.b)
                case p.Key():
                    dev.key(msg.k, msg.mods)
                case p.Text():
                    dev.type_text(msg.s)
    except WebSocketDisconnect:
        pass


# must stay last, or it shadows the routes above
app.mount("/", StaticFiles(directory=Path(__file__).parent / "static", html=True), name="static")