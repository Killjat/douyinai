.PHONY: help install login chat upload batch-upload test clean health stop-instances cleanup

help:
	@echo "抖音自动化平台 - 命令"
	@echo ""
	@echo "基础命令:"
	@echo "  make install       - 安装依赖"
	@echo "  make login         - 登录抖音账号"
	@echo "  make chat          - 进入直播间并发送消息"
	@echo "  make upload        - 上传单个视频"
	@echo "  make batch-upload  - 批量上传视频"
	@echo ""
	@echo "维护命令:"
	@echo "  make health        - 检查系统健康状态"
	@echo "  make stop-instances - 停止所有运行中的实例"
	@echo "  make cleanup       - 清理实例和 profiles"
	@echo ""
	@echo "开发命令:"
	@echo "  make test          - 运行测试"
	@echo "  make clean         - 清理临时文件"

install:
	pip3 install -r requirements.txt

login:
	python3 login_douyin_user.py

chat:
	@read -p "主播名字: " name; \
	python3 cli.py chat $$name

upload:
	@read -p "视频路径: " path; \
	python3 cli.py upload $$path

batch-upload:
	@read -p "视频目录: " dir; \
	python3 cli.py batch-upload $$dir

health:
	python3 scripts/tools/check_health.py

stop-instances:
	python3 scripts/tools/stop_all_instances.py

cleanup:
	@echo "清理实例..."
	python3 scripts/tools/cleanup_instances.py
	@echo ""
	@echo "清理 profiles..."
	python3 scripts/tools/cleanup_profiles.py

test:
	python3 -m unittest tests/test_live_service.py

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name ".DS_Store" -delete
