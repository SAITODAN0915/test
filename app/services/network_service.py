import os
import logging
from contextlib import contextmanager
from netmiko import ConnectHandler, NetmikoTimeoutException, NetmikoAuthenticationException

logger = logging.getLogger(__name__)

DEVICE_USERNAME = os.getenv("DEVICE_USERNAME", "admin")
DEVICE_PASSWORD = os.getenv("DEVICE_PASSWORD", "")
DEVICE_ENABLE_SECRET = os.getenv("DEVICE_ENABLE_SECRET", "")


@contextmanager
def device_connection(host: str, device_type: str, port: int = 22):
    """SSH接続のコンテキストマネージャー"""
    connection = None
    try:
        connection = ConnectHandler(
            host=host,
            device_type=device_type,
            username=DEVICE_USERNAME,
            password=DEVICE_PASSWORD,
            secret=DEVICE_ENABLE_SECRET,
            port=port,
        )
        connection.enable()
        yield connection
    except NetmikoAuthenticationException as e:
        logger.error(f"認証エラー {host}: {e}")
        raise
    except NetmikoTimeoutException as e:
        logger.error(f"接続タイムアウト {host}: {e}")
        raise
    finally:
        if connection:
            connection.disconnect()


def send_config(host: str, device_type: str, commands: list[str], port: int = 22) -> str:
    """設定コマンドを送信して結果を返す"""
    with device_connection(host, device_type, port) as conn:
        output = conn.send_config_set(commands)
        conn.save_config()
        return output


def send_command(host: str, device_type: str, command: str, port: int = 22) -> str:
    """showコマンド等を送信して結果を返す"""
    with device_connection(host, device_type, port) as conn:
        return conn.send_command(command)
