from fastapi import APIRouter, HTTPException
from app.schemas.vlan import (
    VLANCreateRequest, VLANDeleteRequest, VLANPortAssignRequest,
    VLANResponse, VLANListResponse
)
from app.services.network_service import send_config, send_command
import logging

router = APIRouter(prefix="/vlan", tags=["VLAN L2"])
logger = logging.getLogger(__name__)


@router.post("/create", response_model=VLANResponse, summary="VLAN作成")
async def create_vlan(req: VLANCreateRequest):
    """新しいVLANを作成します"""
    commands = [f"vlan {req.vlan_id}"]
    if req.name:
        commands.append(f"name {req.name}")
    try:
        send_config(req.host, req.device_type.value, commands)
        return VLANResponse(
            host=req.host,
            vlan_id=req.vlan_id,
            success=True,
            message=f"VLAN {req.vlan_id} を作成しました",
            applied_commands=commands,
        )
    except Exception as e:
        logger.error(f"VLAN作成エラー: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/delete", response_model=VLANResponse, summary="VLAN削除")
async def delete_vlan(req: VLANDeleteRequest):
    """指定したVLANを削除します"""
    commands = [f"no vlan {req.vlan_id}"]
    try:
        send_config(req.host, req.device_type.value, commands)
        return VLANResponse(
            host=req.host,
            vlan_id=req.vlan_id,
            success=True,
            message=f"VLAN {req.vlan_id} を削除しました",
            applied_commands=commands,
        )
    except Exception as e:
        logger.error(f"VLAN削除エラー: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/port/assign", response_model=VLANResponse, summary="ポートにVLAN割り当て")
async def assign_vlan_to_port(req: VLANPortAssignRequest):
    """
    スイッチポートにVLANを割り当てます。
    - mode=access: アクセスポートとして指定VLANに割り当て
    - mode=trunk: トランクポートとして許可VLANを設定
    """
    mode = req.mode.lower()
    if mode not in ("access", "trunk"):
        raise HTTPException(status_code=400, detail="mode は 'access' または 'trunk' を指定してください")

    commands = [
        f"interface {req.interface}",
        "switchport mode " + mode,
    ]
    if mode == "access":
        commands.append(f"switchport access vlan {req.vlan_id}")
    else:
        if req.allowed_vlans:
            commands.append(f"switchport trunk allowed vlan {req.allowed_vlans}")
        else:
            commands.append(f"switchport trunk allowed vlan add {req.vlan_id}")
        if req.native_vlan:
            commands.append(f"switchport trunk native vlan {req.native_vlan}")

    try:
        send_config(req.host, req.device_type.value, commands)
        return VLANResponse(
            host=req.host,
            vlan_id=req.vlan_id,
            success=True,
            message=f"インターフェース {req.interface} に VLAN {req.vlan_id} を割り当てました ({mode}モード)",
            applied_commands=commands,
        )
    except Exception as e:
        logger.error(f"VLANポート割り当てエラー: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/list", response_model=VLANListResponse, summary="VLAN一覧取得")
async def list_vlans(req: dict):
    """スイッチの現在のVLAN一覧を取得します"""
    host = req.get("host")
    device_type = req.get("device_type", "cisco_ios")
    if not host:
        raise HTTPException(status_code=400, detail="host が必要です")
    try:
        output = send_command(host, device_type, "show vlan brief")
        vlans = _parse_vlan_brief(output)
        return VLANListResponse(host=host, vlans=vlans)
    except Exception as e:
        logger.error(f"VLAN一覧取得エラー: {e}")
        raise HTTPException(status_code=500, detail=str(e))


def _parse_vlan_brief(output: str) -> list[dict]:
    vlans = []
    for line in output.splitlines():
        parts = line.split()
        if parts and parts[0].isdigit():
            vlans.append({
                "vlan_id": int(parts[0]),
                "name": parts[1] if len(parts) > 1 else "",
                "status": parts[2] if len(parts) > 2 else "",
                "ports": " ".join(parts[3:]) if len(parts) > 3 else "",
            })
    return vlans
