from fastapi import APIRouter, HTTPException
from app.schemas.access_point import APRadioConfigRequest, SSIDConfigRequest, APResponse
from app.services.network_service import send_config
import logging

router = APIRouter(prefix="/ap", tags=["Access Point"])
logger = logging.getLogger(__name__)


@router.post("/radio/config", response_model=APResponse, summary="APラジオ設定変更")
async def configure_ap_radio(req: APRadioConfigRequest):
    """
    アクセスポイントのラジオ設定を変更します。
    - channel: チャンネル番号
    - tx_power: 送信電力 (dBm)
    - enabled: ラジオの有効/無効
    """
    commands = _build_radio_commands(req)
    if not commands:
        raise HTTPException(status_code=400, detail="変更する設定パラメータを1つ以上指定してください")
    try:
        send_config(req.host, req.device_type.value, commands)
        return APResponse(
            host=req.host,
            ap_name=req.ap_name,
            success=True,
            message=f"AP '{req.ap_name}' の {req.radio} ラジオ設定を変更しました",
            applied_commands=commands,
        )
    except Exception as e:
        logger.error(f"APラジオ設定エラー: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ssid/config", response_model=APResponse, summary="SSID設定変更")
async def configure_ssid(req: SSIDConfigRequest):
    """
    SSIDの設定を変更します。
    - enabled: SSIDの有効/無効
    - vlan_id: マッピングするVLAN
    - security: セキュリティタイプ
    - passphrase: パスフレーズ
    """
    commands = _build_ssid_commands(req)
    if not commands:
        raise HTTPException(status_code=400, detail="変更する設定パラメータを1つ以上指定してください")
    try:
        send_config(req.host, req.device_type.value, commands)
        return APResponse(
            host=req.host,
            success=True,
            message=f"SSID '{req.ssid_name}' の設定を変更しました",
            applied_commands=commands,
        )
    except Exception as e:
        logger.error(f"SSID設定エラー: {e}")
        raise HTTPException(status_code=500, detail=str(e))


def _build_radio_commands(req: APRadioConfigRequest) -> list[str]:
    """Cisco WLC向けのラジオ設定コマンドを生成"""
    commands = []
    radio_slot = "0" if "2.4" in req.radio else "1"

    if req.channel is not None:
        commands.append(
            f"config 802.11{'b' if radio_slot == '0' else 'a'} channel ap {req.ap_name} {req.channel}"
        )
    if req.tx_power is not None:
        commands.append(
            f"config 802.11{'b' if radio_slot == '0' else 'a'} txPower ap {req.ap_name} {req.tx_power}"
        )
    if req.enabled is not None:
        state = "enable" if req.enabled else "disable"
        commands.append(
            f"config 802.11{'b' if radio_slot == '0' else 'a'} {state} ap {req.ap_name}"
        )
    return commands


def _build_ssid_commands(req: SSIDConfigRequest) -> list[str]:
    """Cisco WLC向けのSSID設定コマンドを生成"""
    commands = []

    if req.enabled is not None:
        state = "enable" if req.enabled else "disable"
        commands.append(f"config wlan {state} {req.ssid_name}")

    if req.vlan_id is not None:
        commands.append(f"config wlan interface {req.ssid_name} vlan{req.vlan_id}")

    if req.security is not None:
        sec = req.security.lower()
        if sec == "open":
            commands.append(f"config wlan security none {req.ssid_name}")
        elif sec == "wpa2":
            commands.append(f"config wlan security wpa enable {req.ssid_name}")
            commands.append(f"config wlan security wpa akm psk enable {req.ssid_name}")
            if req.passphrase:
                commands.append(
                    f"config wlan security wpa akm psk set-key ascii {req.passphrase} {req.ssid_name}"
                )
        elif sec == "wpa3":
            commands.append(f"config wlan security wpa3 enable {req.ssid_name}")
            if req.passphrase:
                commands.append(
                    f"config wlan security wpa3 set-key ascii {req.passphrase} {req.ssid_name}"
                )

    return commands
