from pydantic import BaseModel, Field
from typing import Optional
from app.models.device import DeviceType


class DeviceBase(BaseModel):
    host: str = Field(..., description="機器のIPアドレスまたはホスト名")
    device_type: DeviceType = Field(DeviceType.CISCO_IOS, description="機器タイプ")


class VLANCreateRequest(DeviceBase):
    vlan_id: int = Field(..., ge=1, le=4094, description="VLAN ID (1-4094)")
    name: Optional[str] = Field(None, description="VLAN名")


class VLANDeleteRequest(DeviceBase):
    vlan_id: int = Field(..., ge=1, le=4094, description="削除するVLAN ID")


class VLANPortAssignRequest(DeviceBase):
    interface: str = Field(..., description="インターフェース名")
    vlan_id: int = Field(..., ge=1, le=4094, description="VLAN ID")
    mode: str = Field("access", description="access または trunk")
    native_vlan: Optional[int] = Field(None, description="ネイティブVLAN ID (trunkモード時)")
    allowed_vlans: Optional[str] = Field(None, description="許可VLANリスト (例: 10,20,30-40)")


class VLANResponse(BaseModel):
    host: str
    vlan_id: Optional[int] = None
    success: bool
    message: str
    applied_commands: list[str] = []


class VLANListResponse(BaseModel):
    host: str
    vlans: list[dict]
