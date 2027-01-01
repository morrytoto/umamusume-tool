# -*- coding: utf-8 -*-
"""北向接口（本平台提供能力）的唯一清单。契约版本 v1。"""
from dataclasses import dataclass

API_VERSION = "v1"
SCOPES = ("public",)
GATES = ("",)
BOUNDARIES = ("local", "local_process", "external_network", "mixed")
DEP_PREFIXES = ("local", "process", "adapter")


@dataclass(frozen=True)
class ApiSpec:
    method: str
    path: str
    handler: str
    capability: str
    scope: str
    summary: str
    boundary: str = "local"
    deps: tuple = ()
    gate: str = ""
    version: str = API_VERSION

    @property
    def api_id(self):
        return "%s %s" % (self.method, self.path)

    def as_dict(self):
        return {
            "api_id": self.api_id,
            "method": self.method,
            "path": self.path,
            "handler": self.handler,
            "capability": self.capability,
            "scope": self.scope,
            "boundary": self.boundary,
            "deps": list(self.deps),
            "gate": self.gate,
            "summary": self.summary,
            "version": self.version,
        }


API_SPECS = (
    # ---- GET ----
    ApiSpec("GET", "/api/version", "_api_version", "system", "public",
            "讀取目前公版版本號（單一來源 VERSION）", boundary="local", deps=("local:file",)),
    ApiSpec("GET", "/api/check-update", "_api_check_update", "system", "public",
            "查詢 GitHub Releases 是否有新版本（只讀，不自動下載或覆蓋）",
            boundary="external_network", deps=("adapter:github.release",)),
    ApiSpec("GET", "/api/ocr/status", "_api_ocr_status", "ocr", "public",
            "檢查 Windows 繁體中文（zh-Hant-TW）OCR 語言包是否可用",
            boundary="local_process", deps=("process:_ocr_check.py",)),
    ApiSpec("GET", "/api/decks", "_api_decks", "decks", "public",
            "讀取我的配卡方案存檔", boundary="local", deps=("local:json",)),
    ApiSpec("GET", "/api/cards-state", "_api_cards_state", "account", "public",
            "讀取自有支援卡的等級／凸數狀態", boundary="local", deps=("local:json",)),
    ApiSpec("GET", "/api/horse-list", "_api_horse_list", "account", "public",
            "讀取自有馬娘導航清單 HTML", boundary="local", deps=("local:json",)),
    ApiSpec("GET", "/api/catalog", "_api_catalog", "catalog", "public",
            "讀取全服馬娘／支援卡目錄", boundary="local", deps=("local:json",)),
    ApiSpec("GET", "/api/cover", "_api_cover", "media", "public",
            "讀取支援卡封面（本機快取，缺圖時經 GameTora 適配器補抓）",
            boundary="mixed", deps=("local:cache", "adapter:gametora.images")),
    ApiSpec("GET", "/api/parents", "_api_parents", "parents", "public",
            "讀取父母／種馬庫", boundary="local", deps=("local:json",)),
    ApiSpec("GET", "/api/build-status", "_api_build_status", "build", "public",
            "讀取背景重建狀態與日誌尾段", boundary="local", deps=("local:file",)),
    ApiSpec("GET", "/api/mem/status", "_api_mem_status", "memory", "public",
            "同步介面空殼（公版未配置讀取器）", boundary="local", deps=()),
    ApiSpec("GET", "/api/mem/resources", "_api_mem_resources", "memory", "public",
            "同步介面空殼（公版未配置讀取器）", boundary="local", deps=()),
    ApiSpec("GET", "/api/mem/horses-preview", "_api_mem_horses_preview", "memory", "public",
            "同步介面空殼（公版未配置讀取器）", boundary="local", deps=()),
    ApiSpec("GET", "/api/mem/cards-preview", "_api_mem_cards_preview", "memory", "public",
            "同步介面空殼（公版未配置讀取器）", boundary="local", deps=()),
    ApiSpec("GET", "/api/mem/parents-preview", "_api_mem_parents_preview", "memory", "public",
            "同步介面空殼（公版未配置讀取器）", boundary="local", deps=()),
    # ---- POST ----
    ApiSpec("POST", "/api/decks", "_decks_save", "decks", "public",
            "儲存我的配卡方案", boundary="local", deps=("local:json",)),
    ApiSpec("POST", "/api/set-awaken", "_set_awaken", "account", "public",
            "更新自有馬娘覺醒等級", boundary="local_process", deps=("local:json", "process:_build_steps.py")),
    ApiSpec("POST", "/api/set-star", "_set_star", "account", "public",
            "更新自有支援卡綻放星級", boundary="local_process", deps=("local:json", "process:_build_steps.py")),
    ApiSpec("POST", "/api/set-card", "_set_card", "account", "public",
            "更新單張支援卡凸數／等級狀態", boundary="local_process", deps=("local:json", "process:_build_steps.py")),
    ApiSpec("POST", "/api/add-horses", "_api_add_horses", "account", "public",
            "新增自有馬娘", boundary="local_process", deps=("local:json", "process:_build_steps.py")),
    ApiSpec("POST", "/api/save-parent", "_save_parent", "parents", "public",
            "儲存手動錄入的父母／種馬紀錄", boundary="local", deps=("local:json", "local:backup")),
    ApiSpec("POST", "/api/add-cards", "_api_add_cards", "account", "public",
            "新增自有支援卡", boundary="local_process", deps=("local:json", "process:_build_steps.py")),
    ApiSpec("POST", "/api/ocr-match", "_ocr_match", "ocr", "public",
            "OCR 匹配支援卡", boundary="local_process", deps=("process:_ocr.ps1", "local:json")),
    ApiSpec("POST", "/api/ocr-factors", "_ocr_factors", "ocr", "public",
            "OCR 識別因子", boundary="local_process", deps=("process:_ocr2.ps1", "local:json")),
    ApiSpec("POST", "/api/del-parent", "_del_parent", "parents", "public",
            "刪除手動錄入的父母／種馬紀錄", boundary="local", deps=("local:json", "local:backup")),
    ApiSpec("POST", "/api/update-parent", "_update_parent", "parents", "public",
            "更新手動錄入的父母／種馬紀錄", boundary="local", deps=("local:json", "local:backup")),
    ApiSpec("POST", "/api/mem/switch", "_api_mem_switch", "memory", "public",
            "同步介面空殼（公版未配置讀取器）", boundary="local", deps=()),
    ApiSpec("POST", "/api/mem/read", "_api_mem_read", "memory", "public",
            "同步介面空殼（公版未配置讀取器）", boundary="local", deps=()),
    ApiSpec("POST", "/api/mem/horses-apply", "_api_mem_horses_apply", "memory", "public",
            "同步介面空殼（公版未配置讀取器）", boundary="local", deps=()),
    ApiSpec("POST", "/api/mem/cards-apply", "_api_mem_cards_apply", "memory", "public",
            "同步介面空殼（公版未配置讀取器）", boundary="local", deps=()),
    ApiSpec("POST", "/api/mem/parents-apply", "_api_mem_parents_apply", "memory", "public",
            "同步介面空殼（公版未配置讀取器）", boundary="local", deps=()),
)

_BY_KEY = {(s.method.upper(), s.path): s for s in API_SPECS}
if len(_BY_KEY) != len(API_SPECS):
    raise RuntimeError("API_SPECS 有重複的 method + path")


def find_api(method, path):
    return _BY_KEY.get((str(method).upper(), path))


def list_apis(scope=None, capability=None):
    out = API_SPECS
    if scope is not None:
        out = [s for s in out if s.scope == scope]
    if capability is not None:
        out = [s for s in out if s.capability == capability]
    return list(out)


def api_manifest():
    return {
        "version": API_VERSION,
        "scopes": list(SCOPES),
        "boundaries": list(BOUNDARIES),
        "count": len(API_SPECS),
        "apis": [s.as_dict() for s in API_SPECS],
    }
