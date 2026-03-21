#!/bin/bash
# 系统健康检查快捷脚本

cd "$(dirname "$0")/../.."
python3 scripts/tools/check_health.py
