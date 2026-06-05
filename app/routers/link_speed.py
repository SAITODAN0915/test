from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.models.device import DeviceType, LinkSpeed
from app.services.network_service import send_config, send_command
import logging

router = APIRouter(prefix="/link-speed", tags=["Link Speed"])
logger = logging.getLogger(__name__)


class LinkSpeedRequest(BaseModel):
    host: str = Field(..., description="機器のIPアドレスまたはホスト名")
    device_type: DeviceType = Field(DeviceType.CISCO_IOS)
    port: int = Field(22)
    interface: str = Field(..., description="インターフェース名")
    speed: LinkSpeed = Field(..., description="設定するリンクスピード")
    duplex: str = Field("auto", description="duplex設定 (auto/full/half)")


class LinkSpeedBulkRequest(BaseModel):
    host: str = Field(..., description="機器のIPアドレスまたはホスト名")
    device_type: DeviceType = Field(DeviceType.CISCO_IOS)
    port: int = Field(22)
    interfaces: list[str] = Field(..., description="インターフェース名のリスト")
    speed: LinkSpeed = Field(..., description="設定するリンクスピード")
    duplex: str = Field("auto", description="duplex設定")


class LinkSpeedResponse(BaseModel):
    host: str
    interface: str
    success: bool
    message: str
    applied_commands: list[str] = []


@router.post("/set", response_model=LinkSpeedResponse, summary="リンクスピード設定")
async def set_link_speed(req: LinkSpeedRequest):
    """指定したインターフェースのリンクスピードとduplexを設定します"""
    speed_val = req.speed.value
    commands = [f"interface {req.interface}"]

    if speed_val == "auto":
        commands += ["speed auto", "duplex auto"]
    else:
        speed_num = "".join(filter(str.isdigit, speed_val))
        commands.append(f"speed {speed_num}")
        commands.append(f"duplex {req.duplex}")

    try:
        send_config(req.host, req.device_type.value, commands, req.port)
        return LinkSpeedResponse(
            host=req.host,
            interface=req.interface,
            success=True,
            message=f"{req.interface} のリンクスピードを {speed_val} に設定しました",
            applied_commands=commands,
        )
    except Exception as e:
        logger.error(f"リンクスピード設定エラー: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/set-bulk", response_model=list[LinkSpeedResponse], summary="複数ポートのリンクスピード一括設定")
async def set_link_speed_bulk(req: LinkSpeedBulkRequest):
    """複数のインターフェースのリンクスピードを一括設定します"""
    speed_val = req.speed.value
    commands = []

    for iface in req.interfaces:
        commands.append(f"interface {iface}")
        if speed_val == "auto":
            commands += ["speed auto", "duplex auto"]
        else:
            speed_num = "".join(filter(str.isdigit, speed_val))
            commands += [f"speed {speed_num}", f"duplex {req.duplex}"]

    try:
        send_config(req.host, req.device_type.value, commands, req.port)
        return [
            LinkSpeedResponse(
                host=req.host,
                interface=iface,
                success=True,
                message=f"{iface} のリンクスピードを {speed_val} に設定しました",
                applied_commands=[c for c in commands if iface in c or "speed" in c or "duplex" in c],
            )
            for iface in req.interfaces
        ]
    except Exception as e:
        logger.error(f"一括リンクスピード設定エラー: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/status", summary="リンクスピード状態確認")
async def get_link_speed_status(req: dict):
    """インターフェースの現在のリンクスピードを確認します"""
    host = req.get("host")
    device_type = req.get("device_type", "cisco_ios")
    interface = req.get("interface")
    if not host:
        raise HTTPException(status_code=400, detail="host が必要です")
    command = f"show interfaces {interface}" if interface else "show interfaces status"
    try:
        output = send_command(host, device_type, command)
        return {"host": host, "interface": interface, "output": output}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
