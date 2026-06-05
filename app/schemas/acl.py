from pydantic import BaseModel, Field
from typing import Optional
from app.models.device import DeviceType, ACLAction, ACLProtocol


class DeviceBase(BaseModel):
    host: str = Field(..., description="機器のIPアドレスまたはホスト名")
    device_type: DeviceType = Field(DeviceType.CISCO_IOS, description="機器タイプ")


class ACLEntry(BaseModel):
    sequence: Optional[int] = Field(None, description="シーケンス番号")
    action: ACLAction = Field(..., description="permit または deny")
    protocol: ACLProtocol = Field(ACLProtocol.IP, description="プロトコル")
    source: str = Field(..., description="送信元IPアドレス (例: 192.168.1.0 0.0.0.255 または any)")
    destination: str = Field("any", description="宛先IPアドレス")
    source_port: Optional[str] = Field(None, description="送信元ポート")
    destination_port: Optional[str] = Field(None, description="宛先ポート")
    remark: Optional[str] = Field(None, description="コメント")


class ACLCreateRequest(DeviceBase):
    acl_name: str = Field(..., description="ACL名または番号")
    acl_type: str = Field("extended", description="standard または extended")
    entries: list[ACLEntry] = Field(..., description="ACLエントリのリスト")


class ACLApplyRequest(DeviceBase):
    interface: str = Field(..., description="ACLを適用するインターフェース")
    acl_name: str = Field(..., description="ACL名")
    direction: str = Field("in", description="in または out")


class ACLDeleteRequest(DeviceBase):
    acl_name: str = Field(..., description="削除するACL名")


class ACLResponse(BaseModel):
    host: str
    acl_name: str
    success: bool
    message: str
    applied_commands: list[str] = []
