from enum import Enum


class DeviceType(str, Enum):
    CISCO_IOS = "cisco_ios"
    CISCO_IOS_XE = "cisco_ios_xe"
    CISCO_NX_OS = "cisco_nxos"
    JUNIPER_JUNOS = "juniper_junos"
    ARUBA = "aruba_os"
    HP_PROCURVE = "hp_procurve"


class LinkSpeed(str, Enum):
    AUTO = "auto"
    TEN_HALF = "10half"
    TEN_FULL = "10full"
    HUNDRED_HALF = "100half"
    HUNDRED_FULL = "100full"
    THOUSAND_FULL = "1000full"
    TEN_THOUSAND_FULL = "10000full"


class PortState(str, Enum):
    UP = "up"
    DOWN = "down"


class ACLAction(str, Enum):
    PERMIT = "permit"
    DENY = "deny"


class ACLProtocol(str, Enum):
    IP = "ip"
    TCP = "tcp"
    UDP = "udp"
    ICMP = "icmp"
