from pydantic import BaseModel, Field
from typing import Optional
from app.models.device import DeviceType, LinkSpeed, PortState


class DeviceBase(BaseModel):
    host: str = Field(..., description="機器のIPアドレスまたはホスト名")
    device_type: DeviceType = Field(DeviceType.CISCO_IOS, description="機器タイプ")
    port: int = Field(22, description="SSHポート番号")


class PortConfigRequest(DeviceBase):
    interface: str = Field(..., description="インターフェース名 (例: GigabitEthernet0/1)")
    state: Optional[PortState] = Field(None, description="ポート状態")
    description: Optional[str] = Field(None, description="インターフェース説明")
    speed: Optional[LinkSpeed] = Field(None, description="リンクスピード")
    duplex: Optional[str] = Field(None, description="duplex設定 (auto/full/half)")


class PortConfigResponse(BaseModel):
    host: str
    interface: str
    success: bool
    message: str
    applied_commands: list[str] = []


class PortStatusRequest(DeviceBase):
    interface: Optional[str] = Field(None, description="特定のインターフェース名（省略時は全ポート）")


class PortStatusResponse(BaseModel):
    host: str
    interface: str
    status: str
    speed: str
    duplex: str
    description: str
