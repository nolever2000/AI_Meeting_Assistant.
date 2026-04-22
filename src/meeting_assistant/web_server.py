import json
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, field

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from pydantic import BaseModel, Field

from .processor import MeetingAssistant
from .prompt import render_context


class ProcessRequest(BaseModel):
    client_id: str = Field(default="anonymous")
    context: str | list[str] | None = Field(default=None)
    text: str


class ProcessResponse(BaseModel):
    clean_text: str
    translated_text: str
    confidence: float
    client_id: str


@dataclass
class Hub:
    sockets: dict[str, set[WebSocket]] = field(default_factory=lambda: defaultdict(set))

    async def connect(self, client_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.sockets[client_id].add(websocket)

    def disconnect(self, client_id: str, websocket: WebSocket) -> None:
        if client_id in self.sockets:
            self.sockets[client_id].discard(websocket)
            if not self.sockets[client_id]:
                del self.sockets[client_id]

    async def send_to_client(self, client_id: str, payload: dict) -> None:
        peers = self.sockets.get(client_id, set())
        for peer in list(peers):
            await peer.send_text(json.dumps(payload, ensure_ascii=False))

    async def broadcast(self, payload: dict) -> None:
        for peer in self._all_sockets():
            await peer.send_text(json.dumps(payload, ensure_ascii=False))

    def _all_sockets(self) -> Iterable[WebSocket]:
        for peers in self.sockets.values():
            for peer in peers:
                yield peer


def create_app() -> FastAPI:
    app = FastAPI(title="AI Meeting Assistant Server", version="0.2.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    assistant = MeetingAssistant()
    hub = Hub()

    static_dir = Path(__file__).parent / "static"
    app.mount("/dashboard", StaticFiles(directory=static_dir, html=True), name="dashboard")

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/process", response_model=ProcessResponse)
    async def process(req: ProcessRequest) -> ProcessResponse:
        context = req.context
        if isinstance(context, str) and not context.strip():
            context = None

        result = assistant.process(text=req.text, context=context)
        payload = {
            "type": "processed",
            "client_id": req.client_id,
            "context_used": render_context(context or assistant.memory.snapshot()),
            **result,
        }
        await hub.send_to_client(req.client_id, payload)
        await hub.broadcast(payload)

        return ProcessResponse(client_id=req.client_id, **result)

    @app.websocket("/ws/{client_id}")
    async def ws_stream(websocket: WebSocket, client_id: str) -> None:
        await hub.connect(client_id=client_id, websocket=websocket)
        await websocket.send_text(
            json.dumps({"type": "connected", "client_id": client_id}, ensure_ascii=False)
        )
        try:
            while True:
                text = await websocket.receive_text()
                if text.strip().lower() == "ping":
                    await websocket.send_text(json.dumps({"type": "pong"}, ensure_ascii=False))
        except WebSocketDisconnect:
            hub.disconnect(client_id=client_id, websocket=websocket)

    return app


app = create_app()
