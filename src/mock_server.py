"""
Mock Server 模块
用于本地测试的模拟服务器，根据契约定义自动生成路由
"""

from flask import Flask, request, jsonify
from typing import Dict, Any, Optional, Callable
import time
import random


class MockServer:
    """Mock 服务器"""

    def __init__(self, port: int = 8080):
        self.app = Flask(__name__)
        self.port = port
        self.routes = {}
        self.response_mode = "correct"  # correct, error, delayed
        self.delay_seconds = 0

        @self.app.route("/", methods=["GET"])
        def index():
            return jsonify({
                "service": "API Chaos Tester Mock Server",
                "status": "running",
                "port": self.port
            })

    def set_response_mode(self, mode: str):
        """设置响应模式：correct, error, delayed"""
        self.response_mode = mode

    def set_delay(self, seconds: int):
        """设置延迟响应秒数"""
        self.delay_seconds = seconds

    def add_endpoint(self, path: str, method: str, handler: Callable):
        """添加端点处理函数"""
        key = f"{method.upper()}:{path}"
        self.routes[key] = handler

        # 注册路由
        def make_handler(h):
            def wrapper():
                if self.delay_seconds > 0:
                    time.sleep(self.delay_seconds)

                if self.response_mode == "error":
                    return jsonify({
                        "code": 500,
                        "message": "Internal Server Error",
                        "error": "Mock error response"
                    }), 500

                try:
                    result = h()
                    return jsonify(result)
                except Exception as e:
                    return jsonify({
                        "code": 500,
                        "message": str(e),
                        "error": "Handler error"
                    }), 500
            return wrapper

        self.app.add_url_rule(
            path,
            endpoint=key,
            view_func=make_handler(handler),
            methods=[method.upper()]
        )

    def run(self, host: str = "127.0.0.1"):
        """启动服务器"""
        self.app.run(host=host, port=self.port, debug=False)


def create_mock_from_contract(contract, response_mode: str = "correct") -> MockServer:
    """
    根据契约创建 Mock 服务器

    Args:
        contract: Contract 对象
        response_mode: 响应模式

    Returns:
        MockServer 实例
    """
    server = MockServer()

    for endpoint in contract.endpoints:
        path = endpoint.path
        method = endpoint.method.upper()

        def make_handler(ep):
            def handler():
                # 基本验证
                required_params = [p.name for p in ep.parameters if p.required]
                missing = []

                # 根据 method 获取参数
                if request.method in ("GET", "DELETE"):
                    params = request.args.to_dict()
                else:
                    params = request.get_json() or {}

                for p in required_params:
                    if p not in params or params[p] == "":
                        missing.append(p)

                if missing:
                    return {
                        "code": 400,
                        "message": f"Missing required parameters: {', '.join(missing)}",
                        "data": None
                    }

                # 模拟业务逻辑
                return generate_response(ep, params, response_mode)
            return handler

        server.add_endpoint(path, method, make_handler(endpoint))

    return server


def generate_response(endpoint, params: Dict[str, Any], mode: str) -> Dict[str, Any]:
    """生成模拟响应"""
    if mode == "error":
        return {
            "code": 500,
            "message": "Internal server error",
            "data": None
        }

    # 根据接口生成不同的响应
    path = endpoint.path

    if path == "/api/register":
        return {
            "code": 200,
            "message": "Success",
            "data": {
                "register_id": f"REG{time.strftime('%Y%m%d%H%M%S')}",
                "queue_no": str(random.randint(1, 100))
            }
        }

    elif path == "/api/outpatient/charge":
        return {
            "code": 200,
            "message": "Success",
            "data": {
                "charge_id": f"CHG{time.strftime('%Y%m%d%H%M%S')}",
                "total_amount": sum(item.get("amount", 0) for item in params.get("items", []))
            }
        }

    elif path == "/api/inpatient/register":
        return {
            "code": 200,
            "message": "Success",
            "data": {
                "admission_id": f"ADM{time.strftime('%Y%m%d%H%M%S')}",
                "patient_id": params.get("patient_id")
            }
        }

    elif path == "/api/inpatient/discharge":
        return {
            "code": 200,
            "message": "Success",
            "data": {
                "settlement_id": f"SET{time.strftime('%Y%m%d%H%M%S')}",
                "total_amount": params.get("total_amount", 0),
                "self_amount": params.get("self_amount", 0)
            }
        }

    elif path.startswith("/api/emr/"):
        return {
            "code": 200,
            "message": "Success",
            "data": {
                "record_id": f"REC{time.strftime('%Y%m%d%H%M%S')}",
                "patient_id": params.get("patient_id")
            }
        }

    elif path.startswith("/api/lis/"):
        return {
            "code": 200,
            "message": "Success",
            "data": {
                "order_id": f"ORD{time.strftime('%Y%m%d%H%M%S')}",
                "specimen_no": f"SPM{random.randint(10000, 99999)}"
            }
        }

    # 默认响应
    return {
        "code": 200,
        "message": "Success",
        "data": {"result": "ok"}
    }


if __name__ == "__main__":
    # 测试用
    from src.contract_parser import ContractLoader

    # 加载示例契约
    loader = ContractLoader()
    try:
        contract = loader.load_from_file("data/sample_his_contracts.yaml")
    except FileNotFoundError:
        # 尝试从项目根目录运行
        import os
        os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        contract = loader.load_from_file("data/sample_his_contracts.yaml")

    server = create_mock_from_contract(contract)
    print(f"Starting mock server on http://127.0.0.1:8080")
    print("Available endpoints:")
    for ep in contract.endpoints:
        print(f"  {ep.method.upper()} {ep.path}")
    server.run()