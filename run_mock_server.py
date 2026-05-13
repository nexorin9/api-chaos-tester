#!/usr/bin/env python
"""
Mock Server 启动脚本
根据契约定义启动本地测试服务器
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.contract_parser import ContractLoader
from src.mock_server import create_mock_from_contract
import argparse


def main():
    parser = argparse.ArgumentParser(description="启动 API Mock 服务器")
    parser.add_argument(
        "-c", "--contract",
        default="data/sample_his_contracts.yaml",
        help="契约文件路径（默认: data/sample_his_contracts.yaml）"
    )
    parser.add_argument(
        "-p", "--port",
        type=int,
        default=8080,
        help="服务器端口（默认: 8080）"
    )
    parser.add_argument(
        "--mode",
        choices=["correct", "error", "delayed"],
        default="correct",
        help="响应模式（默认: correct）"
    )
    parser.add_argument(
        "--delay",
        type=int,
        default=0,
        help="延迟秒数（默认: 0）"
    )

    args = parser.parse_args()

    # 确保契约文件存在
    contract_path = Path(args.contract)
    if not contract_path.exists():
        print(f"错误：契约文件不存在: {contract_path}")
        return 1

    # 加载契约
    loader = ContractLoader()
    try:
        contract = loader.load_from_file(str(contract_path))
    except Exception as e:
        print(f"错误：加载契约失败: {e}")
        return 1

    # 创建 Mock 服务器
    server = create_mock_from_contract(contract, response_mode=args.mode)
    server.port = args.port

    if args.delay > 0:
        server.set_delay(args.delay)

    print("=" * 50)
    print(f"API Mock Server")
    print("=" * 50)
    print(f"Contract: {contract.name} v{contract.version}")
    print(f"Port: {args.port}")
    print(f"Mode: {args.mode}")
    if args.delay > 0:
        print(f"Delay: {args.delay}s")
    print("-" * 50)
    print("Available endpoints:")

    for ep in contract.endpoints:
        print(f"  {ep.method.upper():6} {ep.path}")

    print("-" * 50)
    print(f"Server running at http://127.0.0.1:{args.port}")
    print("Press Ctrl+C to stop")
    print("=" * 50)

    try:
        server.run()
    except KeyboardInterrupt:
        print("\nServer stopped")
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)