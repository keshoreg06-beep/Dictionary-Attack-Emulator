from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from typing import Optional, List
from app.services.attack_service import attack_service
from app.attack.wordlist import get_wordlist_info, load_wordlist

router = APIRouter()

class StartAttackPayload(BaseModel):
    username: str = "admin"
    target_url: str = "http://127.0.0.1:8000/api/auth/login"
    words: Optional[List[str]] = None
    custom_words: Optional[str] = None
    delay_ms: int = 50
    stop_on_success: bool = True
    use_direct_pipeline: bool = True

@router.post("/start")
async def start_attack(payload: StartAttackPayload):
    result = await attack_service.start_attack(
        username=payload.username,
        target_url=payload.target_url,
        words=payload.words,
        custom_words=payload.custom_words,
        delay_ms=payload.delay_ms,
        stop_on_success=payload.stop_on_success,
        use_direct_pipeline=payload.use_direct_pipeline
    )
    return result

@router.post("/stop")
def stop_attack():
    return attack_service.stop_attack()

@router.get("/status")
def get_status():
    return attack_service.get_status()

@router.get("/wordlists")
def get_wordlist():
    info = get_wordlist_info()
    return info

@router.websocket("/ws")
async def attack_websocket_endpoint(websocket: WebSocket):
    await attack_service.register_websocket(websocket)
    try:
        # Send current status on connect
        await websocket.send_json({
            "type": "INIT",
            "data": attack_service.get_status()
        })
        while True:
            # Keep socket alive and listen for client commands (e.g. ping/stop)
            data = await websocket.receive_text()
            if data == "STOP":
                attack_service.stop_attack()
            elif data == "PING":
                await websocket.send_text("PONG")
    except WebSocketDisconnect:
        attack_service.unregister_websocket(websocket)
    except Exception:
        attack_service.unregister_websocket(websocket)
