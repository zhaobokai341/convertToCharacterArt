"""
字符灰度映射表管理模块
"""

import json
from typing import Optional

import numpy as np


class CharGrayMapManager:
    """字符灰度映射表管理器"""

    def __init__(self):
        self._gray_values: Optional[np.ndarray] = None
        self._chars: Optional[list[str]] = None
        self._is_loaded = False

    def load(self, filepath: str) -> None:
        """
        加载字符灰度映射表

        参数:
            filepath: JSON文件路径
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        char_gray_list = list(data["char_gray_map"])

        self._chars = [char for char, _ in char_gray_list]
        self._gray_values = np.array([gray for _, gray in char_gray_list], dtype=np.int32)
        self._is_loaded = True

    @property
    def is_loaded(self) -> bool:
        return self._is_loaded

    @property
    def gray_values(self) -> np.ndarray:
        if not self._is_loaded:
            raise ValueError("缓存未加载")
        return self._gray_values

    @property
    def chars(self) -> list[str]:
        if not self._is_loaded:
            raise ValueError("缓存未加载")
        return self._chars

    @property
    def size(self) -> int:
        return len(self._chars)
