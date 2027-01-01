# -*- coding: utf-8 -*-
"""南向接口（本平台调用外部系统）的唯一清单。"""
from dataclasses import dataclass

ADAPTER_SCOPES = ("shared",)


@dataclass(frozen=True)
class AdapterSpec:
    adapter_id: str
    name: str
    capability: str
    implementation: str
    visibility: str
    transport: str
    summary: str
    direction: str = "southbound"

    def as_dict(self):
        return {
            "adapter_id": self.adapter_id,
            "name": self.name,
            "direction": self.direction,
            "capability": self.capability,
            "implementation": self.implementation,
            "visibility": self.visibility,
            "transport": self.transport,
            "summary": self.summary,
        }


ADAPTER_SPECS = (
    AdapterSpec(
        adapter_id="gametora.images",
        name="GameTora 圖片",
        capability="media",
        implementation="umalib/adapters/gametora.py",
        visibility="shared",
        transport="https",
        summary="支援卡封面與角色縮圖 URL、Referer/UA、下載與本地快取補圖",
    ),
    AdapterSpec(
        adapter_id="gametora.catalog",
        name="GameTora 總庫資料",
        capability="catalog",
        implementation="gametora_data/更新总库.py",
        visibility="shared",
        transport="https",
        summary="GameTora manifest / 資料檔 / Next.js 單頁增量抓取",
    ),
    AdapterSpec(
        adapter_id="github.release",
        name="GitHub Release",
        capability="update",
        implementation="umalib/adapters/github.py",
        visibility="shared",
        transport="https",
        summary="查詢 GitHub Release 最新版本與下載頁",
    ),
)

_BY_ID = {a.adapter_id: a for a in ADAPTER_SPECS}
if len(_BY_ID) != len(ADAPTER_SPECS):
    raise RuntimeError("ADAPTER_SPECS 有重複的 adapter_id")


def find_adapter(adapter_id):
    return _BY_ID.get(adapter_id)


def list_adapters(visibility=None, capability=None):
    out = ADAPTER_SPECS
    if visibility is not None:
        out = [a for a in out if a.visibility == visibility]
    if capability is not None:
        out = [a for a in out if a.capability == capability]
    return list(out)


def adapter_manifest():
    return {
        "direction": "southbound",
        "count": len(ADAPTER_SPECS),
        "adapters": [a.as_dict() for a in ADAPTER_SPECS],
    }
