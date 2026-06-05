"""
APIエンドポイントのユニットテスト（ネットワーク機器への実接続なし）
"""
import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"


@patch("app.routers.switch.send_config", return_value="")
def test_port_config(mock_send):
    payload = {
        "host": "192.168.1.1",
        "device_type": "cisco_ios",
        "port": 22,
        "interface": "GigabitEthernet0/1",
        "state": "up",
        "description": "uplink",
    }
    res = client.post("/switch/port/config", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert "no shutdown" in data["applied_commands"]


@patch("app.routers.acl.send_config", return_value="")
def test_acl_create(mock_send):
    payload = {
        "host": "192.168.1.1",
        "device_type": "cisco_ios",
        "acl_name": "ACL_TEST",
        "acl_type": "extended",
        "entries": [
            {
                "action": "permit",
                "protocol": "tcp",
                "source": "192.168.1.0 0.0.0.255",
                "destination": "any",
                "destination_port": "80",
            }
        ],
    }
    res = client.post("/acl/create", json=payload)
    assert res.status_code == 200
    assert res.json()["success"] is True


@patch("app.routers.vlan.send_config", return_value="")
def test_vlan_create(mock_send):
    payload = {
        "host": "192.168.1.1",
        "device_type": "cisco_ios",
        "vlan_id": 100,
        "name": "MGMT",
    }
    res = client.post("/vlan/create", json=payload)
    assert res.status_code == 200
    assert res.json()["vlan_id"] == 100


@patch("app.routers.vlan.send_config", return_value="")
def test_vlan_port_assign_access(mock_send):
    payload = {
        "host": "192.168.1.1",
        "device_type": "cisco_ios",
        "interface": "GigabitEthernet0/2",
        "vlan_id": 100,
        "mode": "access",
    }
    res = client.post("/vlan/port/assign", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert any("switchport access vlan 100" in c for c in data["applied_commands"])


@patch("app.routers.link_speed.send_config", return_value="")
def test_link_speed_set(mock_send):
    payload = {
        "host": "192.168.1.1",
        "device_type": "cisco_ios",
        "port": 22,
        "interface": "GigabitEthernet0/1",
        "speed": "1000full",
        "duplex": "full",
    }
    res = client.post("/link-speed/set", json=payload)
    assert res.status_code == 200
    assert res.json()["success"] is True


@patch("app.routers.link_speed.send_config", return_value="")
def test_link_speed_auto(mock_send):
    payload = {
        "host": "192.168.1.1",
        "device_type": "cisco_ios",
        "port": 22,
        "interface": "GigabitEthernet0/1",
        "speed": "auto",
        "duplex": "auto",
    }
    res = client.post("/link-speed/set", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "speed auto" in data["applied_commands"]


@patch("app.routers.access_point.send_config", return_value="")
def test_ap_radio_config(mock_send):
    payload = {
        "host": "192.168.1.100",
        "device_type": "aruba_os",
        "ap_name": "AP-Floor1",
        "radio": "5GHz",
        "channel": 36,
        "tx_power": 17,
    }
    res = client.post("/ap/radio/config", json=payload)
    assert res.status_code == 200
    assert res.json()["success"] is True
