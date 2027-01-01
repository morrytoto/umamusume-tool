# -*- coding: utf-8 -*-
"""北向接口契约与路由注册表。

本包只描述“本平台对外提供哪些能力”，不负责实际 HTTP 收发；
_serve.py 通过 find_api() 按 method + path 分发到 Handler 方法。
"""
from .registry import (
    API_VERSION,
    SCOPES,
    GATES,
    BOUNDARIES,
    DEP_PREFIXES,
    ApiSpec,
    API_SPECS,
    find_api,
    list_apis,
    api_manifest,
)

__all__ = [
    "API_VERSION",
    "SCOPES",
    "GATES",
    "BOUNDARIES",
    "DEP_PREFIXES",
    "ApiSpec",
    "API_SPECS",
    "find_api",
    "list_apis",
    "api_manifest",
]
