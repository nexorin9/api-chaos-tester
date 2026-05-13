"""
测试执行器模块
负责向接口发送测试请求，记录响应结果
"""

import time
import requests
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from enum import Enum


class TestResultStatus(Enum):
    """测试结果状态"""
    PASS = "pass"
    FAIL = "fail"
    ERROR = "error"
    SKIP = "skip"


@dataclass
class TestResult:
    """单个测试用例结果"""
    test_name: str
    endpoint: str
    method: str
    status: TestResultStatus = TestResultStatus.FAIL
    request_data: Optional[Dict[str, Any]] = None
    response_status_code: Optional[int] = None
    response_body: Optional[Dict[str, Any]] = None
    response_headers: Optional[Dict[str, str]] = None
    duration_ms: Optional[float] = None
    error_message: Optional[str] = None
    timestamp: str = field(default_factory=lambda: time.strftime("%Y-%m-%d %H:%M:%S"))


class HTTPClient:
    """HTTP 客户端封装"""

    def __init__(self, base_url: Optional[str] = None, timeout: int = 30, max_retries: int = 3):
        self.base_url = base_url.rstrip("/") if base_url else ""
        self.timeout = timeout
        self.max_retries = max_retries
        self.session = requests.Session()

    def set_header(self, key: str, value: str):
        """设置请求头"""
        self.session.headers[key] = value

    def set_api_key(self, api_key: str, header_name: str = "X-API-Key"):
        """设置 API Key"""
        self.session.headers[header_name] = api_key

    def request(
        self,
        method: str,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> requests.Response:
        """
        发送 HTTP 请求

        Args:
            method: HTTP 方法 (GET/POST/PUT/DELETE)
            path: 接口路径
            params: URL 查询参数
            json_data: JSON 请求体
            headers: 额外请求头

        Returns:
            Response 对象
        """
        url = f"{self.base_url}{path}" if self.base_url else path

        request_headers = dict(self.session.headers)
        if headers:
            request_headers.update(headers)

        for attempt in range(self.max_retries):
            try:
                response = self.session.request(
                    method=method.upper(),
                    url=url,
                    params=params,
                    json=json_data,
                    headers=request_headers,
                    timeout=self.timeout,
                )
                return response
            except requests.exceptions.Timeout:
                if attempt == self.max_retries - 1:
                    raise
                time.sleep(1)
            except requests.exceptions.RequestException as e:
                if attempt == self.max_retries - 1:
                    raise
                time.sleep(1)

        raise requests.exceptions.RequestException(f"Max retries exceeded")

    def get(self, path: str, params: Optional[Dict[str, Any]] = None, headers: Optional[Dict[str, str]] = None):
        """GET 请求"""
        return self.request("GET", path, params=params, headers=headers)

    def post(self, path: str, json_data: Optional[Dict[str, Any]] = None, headers: Optional[Dict[str, str]] = None):
        """POST 请求"""
        return self.request("POST", path, json_data=json_data, headers=headers)

    def put(self, path: str, json_data: Optional[Dict[str, Any]] = None, headers: Optional[Dict[str, str]] = None):
        """PUT 请求"""
        return self.request("PUT", path, json_data=json_data, headers=headers)

    def delete(self, path: str, params: Optional[Dict[str, Any]] = None, headers: Optional[Dict[str, str]] = None):
        """DELETE 请求"""
        return self.request("DELETE", path, params=params, headers=headers)

    def close(self):
        """关闭会话"""
        self.session.close()


class TestRunner:
    """单个测试用例执行器"""

    def __init__(self, http_client: HTTPClient, expected_status_code: int = 200):
        self.http_client = http_client
        self.expected_status_code = expected_status_code

    def run(
        self,
        test_name: str,
        endpoint: str,
        method: str,
        params: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> TestResult:
        """
        执行单个测试用例

        Args:
            test_name: 测试名称
            endpoint: 接口路径
            method: HTTP 方法
            params: 查询参数
            json_data: JSON 请求体
            headers: 额外请求头

        Returns:
            TestResult 对象
        """
        result = TestResult(
            test_name=test_name,
            endpoint=endpoint,
            method=method.upper(),
        )

        start_time = time.time()
        try:
            if method.upper() == "GET":
                response = self.http_client.get(endpoint, params=params, headers=headers)
            elif method.upper() == "POST":
                response = self.http_client.post(endpoint, json_data=json_data, headers=headers)
            elif method.upper() == "PUT":
                response = self.http_client.put(endpoint, json_data=json_data, headers=headers)
            elif method.upper() == "DELETE":
                response = self.http_client.delete(endpoint, params=params, headers=headers)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            result.response_status_code = response.status_code
            result.response_headers = dict(response.headers)

            try:
                result.response_body = response.json()
            except Exception:
                result.response_body = {"raw": response.text[:500]}

            # 判断是否通过：检查状态码是否匹配预期
            if response.status_code == self.expected_status_code:
                result.status = TestResultStatus.PASS
            else:
                result.status = TestResultStatus.FAIL

        except requests.exceptions.Timeout:
            result.status = TestResultStatus.ERROR
            result.error_message = f"Request timeout after {self.http_client.timeout}s"
        except requests.exceptions.RequestException as e:
            result.status = TestResultStatus.ERROR
            result.error_message = str(e)
        except Exception as e:
            result.status = TestResultStatus.ERROR
            result.error_message = f"Unexpected error: {str(e)}"
        finally:
            result.duration_ms = (time.time() - start_time) * 1000

        result.request_data = json_data or params

        return result


class BatchRunner:
    """批量测试执行器"""

    def __init__(self, http_client: HTTPClient, expected_status_code: int = 200):
        self.http_client = http_client
        self.test_runner = TestRunner(http_client, expected_status_code)
        self.results: List[TestResult] = []

    def run_batch(
        self,
        test_cases: List[Dict[str, Any]],
        stop_on_error: bool = False,
    ) -> List[TestResult]:
        """
        批量执行测试用例

        Args:
            test_cases: 测试用例列表，每项包含:
                - name: 测试名称
                - endpoint: 接口路径
                - method: HTTP 方法
                - params: 查询参数 (可选)
                - json_data: JSON 请求体 (可选)
                - headers: 额外请求头 (可选)
            stop_on_error: 遇到错误是否停止

        Returns:
            测试结果列表
        """
        self.results = []

        for test_case in test_cases:
            result = self.test_runner.run(
                test_name=test_case.get("name", "unnamed"),
                endpoint=test_case.get("endpoint", "/"),
                method=test_case.get("method", "GET"),
                params=test_case.get("params"),
                json_data=test_case.get("json_data"),
                headers=test_case.get("headers"),
            )
            self.results.append(result)

            if stop_on_error and result.status == TestResultStatus.ERROR:
                break

        return self.results

    def get_summary(self) -> Dict[str, Any]:
        """获取测试摘要"""
        total = len(self.results)
        passed = sum(1 for r in self.results if r.status == TestResultStatus.PASS)
        failed = sum(1 for r in self.results if r.status == TestResultStatus.FAIL)
        errors = sum(1 for r in self.results if r.status == TestResultStatus.ERROR)
        skipped = sum(1 for r in self.results if r.status == TestResultStatus.SKIP)

        avg_duration = 0.0
        if self.results:
            durations = [r.duration_ms for r in self.results if r.duration_ms is not None]
            if durations:
                avg_duration = sum(durations) / len(durations)

        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "skipped": skipped,
            "pass_rate": round(passed / total * 100, 2) if total > 0 else 0.0,
            "avg_duration_ms": round(avg_duration, 2),
        }

    def get_failures(self) -> List[TestResult]:
        """获取失败的测试结果"""
        return [r for r in self.results if r.status in (TestResultStatus.FAIL, TestResultStatus.ERROR)]

    def get_all_results(self) -> List[TestResult]:
        """获取所有测试结果"""
        return self.results