#!/usr/bin/env python3
"""
LiveService 基础测试
"""

import unittest
from unittest.mock import patch

from src.services.live_service import LiveService


class TestLiveService(unittest.TestCase):
    def test_create_service_without_api_key(self):
        """未配置 API Key 时也应可创建服务（进入硬编码模式）"""
        with patch.dict("os.environ", {"DEEPSEEK_API_KEY": ""}, clear=False):
            service = LiveService(deepseek_api_key=None)
        self.assertIsNotNone(service)
        self.assertIsNone(service.deepseek)


if __name__ == "__main__":
    unittest.main()
