# -*- coding: utf-8 -*-
"""南向接口适配器（本平台调用外部系统）的清单与实现入口。"""
from .registry import (
    ADAPTER_SCOPES,
    AdapterSpec,
    ADAPTER_SPECS,
    find_adapter,
    list_adapters,
    adapter_manifest,
)

__all__ = [
    "ADAPTER_SCOPES",
    "AdapterSpec",
    "ADAPTER_SPECS",
    "find_adapter",
    "list_adapters",
    "adapter_manifest",
]
