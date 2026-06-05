from fastapi import APIRouter, HTTPException
from app.schemas.switch import PortConfigRequest, PortConfigResponse, PortStatusRequest, PortStatusResponse
from app.services.network_service import send_config, send_command
import logging

router = APIRouter(prefix="/switch", tags=["Switch"])
logger = logging.getLogger(__name__)


def _build_interface_commands(req: PortConfigRequest) -> list[str]:
    commands = [f"interface {req.interface}"]
    if req.description is not None:
        commands.append(f"description {req.description}")
    if req.state is not None:
        commands.append("no shutdown" if req.state == "up" else "shutdown")
    if req.speed is not None:
        speed_val = req.speed.value
        if speed_val == "auto":
            commands.append("speed auto")
        else:
            # 例: 1000full → speed 1000
            speed_num = "".join(filter(str.isdigit, speed_val))
            commands.append(f"speed {speed_num}")
    if req.duplex is not None:
        commands.append(f"duplex {req.duplex}")
    return commands


@router.post("/port/config", response_model=PortConfigResponse, summary="ポート設定変更")
async def configure_port(req: PortConfigRequest):
    """
    スイッチポートの設定を変更します。
    - state: up (no shutdown) / down (shutdown)
    - speed: リンクスピード設定
    - duplex: duplex設定
    - description: ポート説明
    """
    commands = _build_interface_commands(req)
    if len(commands) <= 1:
        raise HTTPException(status_code=400, detail="変更する設定パラメータを1つ以上指定してください")
    try:
        send_config(req.host, req.device_type.value, commands, req.port)
        return PortConfigResponse(
            host=req.host,
            interface=req.interface,
            success=True,
            message="ポート設定を適用しました",
            applied_commands=commands,
        )
    except Exception as e:
        logger.error(f"ポート設定エラー: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/port/status", response_model=list[PortStatusResponse], summary="ポート状態取得")
async def get_port_status(req: PortStatusRequest):
    """スイッチポートの現在の状態を取得します"""
    command = "show interfaces status"
    if req.interface:
        command = f"show interfaces {req.interface} status"
    try:
        output = send_command(req.host, req.device_type.value, command, req.port)
        return _parse_port_status(req.host, output, req.interface)
    except Exception as e:
        logger.error(f"ポート状態取得エラー: {e}")
        raise HTTPException(status_code=500, detail=str(e))


def _parse_port_status(host: str, output: str, interface: str | None) -> list[PortStatusResponse]:
    results = []
    for line in output.splitlines():
        parts = line.split()
        if len(parts) >= 4 and parts[0] not in ("Port", "Interface"):
            results.append(PortStatusResponse(
                host=host,
                interface=parts[0],
                status=parts[1] if len(parts) > 1 else "unknown",
                speed=parts[3] if len(parts) > 3 else "unknown",
                duplex=parts[2] if len(parts) > 2 else "unknown",
                description=" ".join(parts[4:]) if len(parts) > 4 else "",
            ))
    return results
