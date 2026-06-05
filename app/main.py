from fastapi import FastAPI
from dotenv import load_dotenv
from app.routers import switch, acl, vlan, access_point, link_speed

load_dotenv()

app = FastAPI(
    title="ネットワーク自動管理API",
    description=(
        "スイッチ・ACL・アクセスポイント・VLAN・リンクスピードをAPIで自動管理するシステム。\n\n"
        "管理対象: Cisco IOS/IOS-XE/NX-OS, Juniper JunOS, Aruba, HP ProCurve"
    ),
    version="1.0.0",
)

app.include_router(switch.router)
app.include_router(acl.router)
app.include_router(vlan.router)
app.include_router(access_point.router)
app.include_router(link_speed.router)


@app.get("/", tags=["Health"])
async def root():
    return {"status": "ok", "message": "ネットワーク自動管理API が稼働中です"}


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy"}
