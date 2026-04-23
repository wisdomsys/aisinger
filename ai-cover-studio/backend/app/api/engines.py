# ===========================
# AI Cover Studio - 引擎管理 API
# ===========================
from fastapi import APIRouter, Depends, HTTPException
from typing import List

from app.core.config import ENGINES
from app.schemas.schemas import EngineInfo, EngineStatus, ApiResponse

router = APIRouter()


@router.get("/list", response_model=List[EngineInfo], summary="获取引擎列表")
async def list_engines():
    """获取所有可用的 AI 翻唱引擎信息"""
    return [
        EngineInfo(
            id=engine_id,
            name=engine["name"],
            description=engine["description"],
            enabled=engine["enabled"],
        )
        for engine_id, engine in ENGINES.items()
    ]


@router.get("/{engine_id}", response_model=EngineInfo, summary="获取引擎详情")
async def get_engine(engine_id: str):
    """获取指定引擎的详细信息"""
    if engine_id not in ENGINES:
        raise HTTPException(status_code=404, detail=f"引擎不存在: {engine_id}")
    engine = ENGINES[engine_id]
    return EngineInfo(
        id=engine_id,
        name=engine["name"],
        description=engine["description"],
        enabled=engine["enabled"],
    )


@router.get("/{engine_id}/status", response_model=EngineStatus, summary="获取引擎状态")
async def get_engine_status(engine_id: str):
    """获取引擎的运行状态（在线/离线/忙碌）"""
    if engine_id not in ENGINES:
        raise HTTPException(status_code=404, detail=f"引擎不存在: {engine_id}")

    import httpx
    engine = ENGINES[engine_id]
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(f"{engine['base_url']}/health")
            if resp.status_code == 200:
                data = resp.json()
                return EngineStatus(
                    engine_id=engine_id,
                    status="online",
                    gpu_usage=data.get("gpu_usage"),
                    queue_size=data.get("queue_size", 0),
                )
    except Exception:
        pass

    return EngineStatus(
        engine_id=engine_id,
        status="offline",
        queue_size=0,
    )


@router.get("/{engine_id}/models", summary="获取引擎可用模型")
async def get_engine_models(engine_id: str):
    """获取指定引擎可用的模型列表"""
    if engine_id not in ENGINES:
        raise HTTPException(status_code=404, detail=f"引擎不存在: {engine_id}")

    import httpx
    engine = ENGINES[engine_id]
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(f"{engine['base_url']}/models")
            if resp.status_code == 200:
                return resp.json()
    except Exception:
        pass

    return {"engine_id": engine_id, "models": [], "message": "引擎离线，无法获取模型列表"}
