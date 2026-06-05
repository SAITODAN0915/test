from fastapi import APIRouter, HTTPException
from app.schemas.acl import ACLCreateRequest, ACLApplyRequest, ACLDeleteRequest, ACLResponse
from app.services.network_service import send_config
import logging

router = APIRouter(prefix="/acl", tags=["ACL"])
logger = logging.getLogger(__name__)


def _build_acl_commands(req: ACLCreateRequest) -> list[str]:
    commands = []
    acl_type = req.acl_type.lower()

    for entry in req.entries:
        if entry.remark:
            commands.append(f"ip access-list {acl_type} {req.acl_name}")
            commands.append(f" remark {entry.remark}")
            continue

        seq = f"{entry.sequence} " if entry.sequence else ""
        action = entry.action.value
        protocol = entry.protocol.value

        if acl_type == "standard":
            commands.append(f"ip access-list standard {req.acl_name}")
            commands.append(f" {seq}{action} {entry.source}")
        else:
            src_port = f"eq {entry.source_port}" if entry.source_port else ""
            dst_port = f"eq {entry.destination_port}" if entry.destination_port else ""
            commands.append(f"ip access-list extended {req.acl_name}")
            commands.append(
                f" {seq}{action} {protocol} {entry.source} {src_port} {entry.destination} {dst_port}".strip()
            )

    return commands


@router.post("/create", response_model=ACLResponse, summary="ACL作成・更新")
async def create_acl(req: ACLCreateRequest):
    """ACLを作成または更新します（extended/standard両対応）"""
    commands = _build_acl_commands(req)
    if not commands:
        raise HTTPException(status_code=400, detail="ACLエントリが空です")
    try:
        send_config(req.host, req.device_type.value, commands)
        return ACLResponse(
            host=req.host,
            acl_name=req.acl_name,
            success=True,
            message="ACLを作成しました",
            applied_commands=commands,
        )
    except Exception as e:
        logger.error(f"ACL作成エラー: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/apply", response_model=ACLResponse, summary="インターフェースにACLを適用")
async def apply_acl(req: ACLApplyRequest):
    """指定したインターフェースにACLを適用します"""
    direction = req.direction.lower()
    if direction not in ("in", "out"):
        raise HTTPException(status_code=400, detail="direction は 'in' または 'out' を指定してください")
    commands = [
        f"interface {req.interface}",
        f"ip access-group {req.acl_name} {direction}",
    ]
    try:
        send_config(req.host, req.device_type.value, commands)
        return ACLResponse(
            host=req.host,
            acl_name=req.acl_name,
            success=True,
            message=f"ACL '{req.acl_name}' を {req.interface} の {direction} 方向に適用しました",
            applied_commands=commands,
        )
    except Exception as e:
        logger.error(f"ACL適用エラー: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/delete", response_model=ACLResponse, summary="ACL削除")
async def delete_acl(req: ACLDeleteRequest):
    """指定したACLを削除します"""
    commands = [f"no ip access-list extended {req.acl_name}"]
    try:
        send_config(req.host, req.device_type.value, commands)
        return ACLResponse(
            host=req.host,
            acl_name=req.acl_name,
            success=True,
            message=f"ACL '{req.acl_name}' を削除しました",
            applied_commands=commands,
        )
    except Exception as e:
        logger.error(f"ACL削除エラー: {e}")
        raise HTTPException(status_code=500, detail=str(e))
