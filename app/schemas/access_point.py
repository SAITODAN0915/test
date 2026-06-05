from pydantic import BaseModel, Field
from typing import Optional
from app.models.device import DeviceType


class DeviceBase(BaseModel):
    host: str = Field(..., description="コントローラーまたはAPのIPアドレス")
    device_type: DeviceType = Field(DeviceType.ARUBA, description="機器タイプ")


class APRadioConfigRequest(DeviceBase):
    ap_name: str = Field(..., description="AP名")
    radio: str = Field("2.4GHz", description="2.4GHz または 5GHz")
    channel: Optional[int] = Field(None, description="チャンネル番号")
    tx_power: Optional[int] = Field(None, ge=1, le=30, description="送信電力 (dBm)")
    enabled: Optional[bool] = Field(None, description="ラジオの有効/無効")


class SSIDConfigRequest(DeviceBase):
    ssid_name: str = Field(..., description="SSID名")
    enabled: Optional[bool] = Field(None, description="SSIDの有効/無効")
    vlan_id: Optional[int] = Field(None, description="マッピングするVLAN ID")
    security: Optional[str] = Field(None, description="セキュリティタイプ (open/wpa2/wpa3)")
    passphrase: Optional[str] = Field(None, description="パスフレーズ")


class APResponse(BaseModel):
    host: str
    ap_name: Optional[str] = None
    success: bool
    message: str
    applied_commands: list[str] = []
