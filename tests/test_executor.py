"""
测试执行器单元测试
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import requests

from src.test_executor import (
    HTTPClient,
    TestRunner,
    BatchRunner,
    TestResult,
    TestResultStatus,
)


class TestHTTPClient:
    """HTTPClient 测试"""

    def test_init_with_base_url(self):
        """测试带 base_url 初始化"""
        client = HTTPClient(base_url="http://localhost:8000")
        assert client.base_url == "http://localhost:8000"

    def test_init_without_base_url(self):
        """测试不带 base_url 初始化"""
        client = HTTPClient()
        assert client.base_url == ""

    def test_set_header(self):
        """测试设置请求头"""
        client = HTTPClient()
        client.set_header("Content-Type", "application/json")
        assert client.session.headers["Content-Type"] == "application/json"

    def test_set_api_key(self):
        """测试设置 API Key"""
        client = HTTPClient()
        client.set_api_key("test-key-123")
        assert client.session.headers["X-API-Key"] == "test-key-123"

    def test_set_api_key_custom_header(self):
        """测试自定义 API Key header"""
        client = HTTPClient()
        client.set_api_key("test-key-123", header_name="Authorization")
        assert client.session.headers["Authorization"] == "test-key-123"

    @patch("requests.Session.request")
    def test_get_request(self, mock_request):
        """测试 GET 请求"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.headers = {}
        mock_response.json.return_value = {"status": "ok"}
        mock_request.return_value = mock_response

        client = HTTPClient(base_url="http://localhost:8000")
        response = client.get("/api/test")

        assert response.status_code == 200
        mock_request.assert_called_once()

    @patch("requests.Session.request")
    def test_post_request(self, mock_request):
        """测试 POST 请求"""
        mock_response = Mock()
        mock_response.status_code = 201
        mock_response.headers = {}
        mock_response.json.return_value = {"id": 1}
        mock_request.return_value = mock_response

        client = HTTPClient(base_url="http://localhost:8000")
        response = client.post("/api/test", json_data={"name": "test"})

        assert response.status_code == 201

    @patch("requests.Session.request")
    def test_put_request(self, mock_request):
        """测试 PUT 请求"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.headers = {}
        mock_response.json.return_value = {"updated": True}
        mock_request.return_value = mock_response

        client = HTTPClient(base_url="http://localhost:8000")
        response = client.put("/api/test/1", json_data={"name": "updated"})

        assert response.status_code == 200

    @patch("requests.Session.request")
    def test_delete_request(self, mock_request):
        """测试 DELETE 请求"""
        mock_response = Mock()
        mock_response.status_code = 204
        mock_response.headers = {}
        mock_request.return_value = mock_response

        client = HTTPClient(base_url="http://localhost:8000")
        response = client.delete("/api/test/1")

        assert response.status_code == 204

    @patch("requests.Session.request")
    def test_request_with_params(self, mock_request):
        """测试带参数请求"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.headers = {}
        mock_response.json.return_value = {}
        mock_request.return_value = mock_response

        client = HTTPClient(base_url="http://localhost:8000")
        client.get("/api/search", params={"keyword": "test", "page": 1})

        call_args = mock_request.call_args
        assert call_args.kwargs["params"] == {"keyword": "test", "page": 1}

    @patch("requests.Session.request")
    def test_timeout_handling(self, mock_request):
        """测试超时处理"""
        mock_request.side_effect = requests.exceptions.Timeout("Connection timeout")

        client = HTTPClient(base_url="http://localhost:8000", timeout=5, max_retries=2)

        with pytest.raises(requests.exceptions.Timeout):
            client.get("/api/test")

    @patch("requests.Session.request")
    def test_request_exception_handling(self, mock_request):
        """测试请求异常处理"""
        mock_request.side_effect = requests.exceptions.ConnectionError("Connection refused")

        client = HTTPClient(base_url="http://localhost:8000", max_retries=1)

        with pytest.raises(requests.exceptions.ConnectionError):
            client.get("/api/test")


class TestTestResult:
    """TestResult 数据类测试"""

    def test_create_result(self):
        """测试创建结果对象"""
        result = TestResult(
            test_name="test_api",
            endpoint="/api/test",
            method="GET",
            status=TestResultStatus.PASS,
        )
        assert result.test_name == "test_api"
        assert result.endpoint == "/api/test"
        assert result.method == "GET"
        assert result.status == TestResultStatus.PASS
        assert result.timestamp is not None

    def test_result_with_response(self):
        """测试带响应信息的结果"""
        result = TestResult(
            test_name="test_api",
            endpoint="/api/test",
            method="POST",
            status=TestResultStatus.PASS,
            request_data={"name": "test"},
            response_status_code=200,
            response_body={"success": True},
            duration_ms=150.5,
        )
        assert result.response_status_code == 200
        assert result.response_body == {"success": True}
        assert result.duration_ms == 150.5


class TestTestRunner:
    """TestRunner 测试"""

    @patch("src.test_executor.HTTPClient")
    def test_run_get_success(self, mock_http_client_class):
        """测试 GET 请求成功"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.headers = {"Content-Type": "application/json"}
        mock_response.json.return_value = {"data": "test"}

        mock_client = Mock()
        mock_client.get.return_value = mock_response
        mock_http_client_class.return_value = mock_client

        runner = TestRunner(mock_client, expected_status_code=200)
        result = runner.run(
            test_name="get_test",
            endpoint="/api/test",
            method="GET",
            params={"page": 1},
        )

        assert result.status == TestResultStatus.PASS
        assert result.response_status_code == 200
        mock_client.get.assert_called_once()

    @patch("src.test_executor.HTTPClient")
    def test_run_post_success(self, mock_http_client_class):
        """测试 POST 请求成功"""
        mock_response = Mock()
        mock_response.status_code = 201
        mock_response.headers = {}
        mock_response.json.return_value = {"id": 123}

        mock_client = Mock()
        mock_client.post.return_value = mock_response
        mock_http_client_class.return_value = mock_client

        runner = TestRunner(mock_client, expected_status_code=201)
        result = runner.run(
            test_name="post_test",
            endpoint="/api/test",
            method="POST",
            json_data={"name": "test"},
        )

        assert result.status == TestResultStatus.PASS
        assert result.response_status_code == 201

    @patch("src.test_executor.HTTPClient")
    def test_run_status_mismatch(self, mock_http_client_class):
        """测试状态码不匹配"""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.headers = {}
        mock_response.json.return_value = {"error": "Not found"}

        mock_client = Mock()
        mock_client.get.return_value = mock_response
        mock_http_client_class.return_value = mock_client

        runner = TestRunner(mock_client, expected_status_code=200)
        result = runner.run(
            test_name="not_found_test",
            endpoint="/api/nonexist",
            method="GET",
        )

        assert result.status == TestResultStatus.FAIL
        assert result.response_status_code == 404

    @patch("src.test_executor.HTTPClient")
    def test_run_timeout(self, mock_http_client_class):
        """测试超时"""
        mock_client = Mock()
        mock_client.get.side_effect = requests.exceptions.Timeout("Connection timeout")
        mock_http_client_class.return_value = mock_client

        runner = TestRunner(mock_client, expected_status_code=200)
        result = runner.run(
            test_name="timeout_test",
            endpoint="/api/slow",
            method="GET",
        )

        assert result.status == TestResultStatus.ERROR
        assert "timeout" in result.error_message.lower()

    @patch("src.test_executor.HTTPClient")
    def test_run_connection_error(self, mock_http_client_class):
        """测试连接错误"""
        mock_client = Mock()
        mock_client.get.side_effect = requests.exceptions.ConnectionError("Connection refused")
        mock_http_client_class.return_value = mock_client

        runner = TestRunner(mock_client, expected_status_code=200)
        result = runner.run(
            test_name="error_test",
            endpoint="/api/test",
            method="GET",
        )

        assert result.status == TestResultStatus.ERROR

    @patch("src.test_executor.HTTPClient")
    def test_run_duration_recorded(self, mock_http_client_class):
        """测试耗时记录"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.headers = {}
        mock_response.json.return_value = {}

        mock_client = Mock()
        mock_client.get.return_value = mock_response
        mock_http_client_class.return_value = mock_client

        runner = TestRunner(mock_client, expected_status_code=200)
        result = runner.run(
            test_name="duration_test",
            endpoint="/api/test",
            method="GET",
        )

        assert result.duration_ms is not None
        assert result.duration_ms >= 0


class TestBatchRunner:
    """BatchRunner 测试"""

    @patch("src.test_executor.HTTPClient")
    def test_run_batch_empty(self, mock_http_client_class):
        """测试空批次"""
        mock_client = Mock()
        mock_http_client_class.return_value = mock_client

        runner = BatchRunner(mock_client)
        results = runner.run_batch([])

        assert len(results) == 0

    @patch("src.test_executor.HTTPClient")
    def test_run_batch_single(self, mock_http_client_class):
        """测试单条测试"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.headers = {}
        mock_response.json.return_value = {}

        mock_client = Mock()
        mock_client.get.return_value = mock_response
        mock_http_client_class.return_value = mock_client

        runner = BatchRunner(mock_client, expected_status_code=200)
        test_cases = [
            {
                "name": "single_test",
                "endpoint": "/api/test",
                "method": "GET",
            }
        ]

        results = runner.run_batch(test_cases)
        assert len(results) == 1
        assert results[0].test_name == "single_test"

    @patch("src.test_executor.HTTPClient")
    def test_run_batch_multiple(self, mock_http_client_class):
        """测试多条测试"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.headers = {}
        mock_response.json.return_value = {}

        mock_client = Mock()
        mock_client.get.return_value = mock_response
        mock_http_client_class.return_value = mock_client

        runner = BatchRunner(mock_client, expected_status_code=200)
        test_cases = [
            {"name": "test1", "endpoint": "/api/1", "method": "GET"},
            {"name": "test2", "endpoint": "/api/2", "method": "GET"},
            {"name": "test3", "endpoint": "/api/3", "method": "GET"},
        ]

        results = runner.run_batch(test_cases)
        assert len(results) == 3

    @patch("src.test_executor.HTTPClient")
    def test_run_batch_stop_on_error(self, mock_http_client_class):
        """测试遇错停止"""
        mock_client = Mock()
        mock_client.get.side_effect = requests.exceptions.ConnectionError("Error")

        runner = BatchRunner(mock_client, expected_status_code=200)
        test_cases = [
            {"name": "test1", "endpoint": "/api/1", "method": "GET"},
            {"name": "test2", "endpoint": "/api/2", "method": "GET"},
            {"name": "test3", "endpoint": "/api/3", "method": "GET"},
        ]

        results = runner.run_batch(test_cases, stop_on_error=True)
        # 遇到错误后应该停止，所以只执行了1条
        assert len(results) == 1

    @patch("src.test_executor.HTTPClient")
    def test_get_summary(self, mock_http_client_class):
        """测试获取摘要"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.headers = {}
        mock_response.json.return_value = {}

        mock_client = Mock()
        mock_client.get.return_value = mock_response
        mock_http_client_class.return_value = mock_client

        runner = BatchRunner(mock_client, expected_status_code=200)
        test_cases = [
            {"name": "test1", "endpoint": "/api/1", "method": "GET"},
            {"name": "test2", "endpoint": "/api/2", "method": "GET"},
        ]

        runner.run_batch(test_cases)
        summary = runner.get_summary()

        assert summary["total"] == 2
        assert "passed" in summary
        assert "failed" in summary
        assert "pass_rate" in summary

    @patch("src.test_executor.HTTPClient")
    def test_get_failures(self, mock_http_client_class):
        """测试获取失败结果"""
        mock_client = Mock()

        runner = BatchRunner(mock_client, expected_status_code=200)

        # 手动添加一些结果
        result1 = TestResult("test1", "/api/1", "GET", TestResultStatus.PASS)
        result2 = TestResult("test2", "/api/2", "GET", TestResultStatus.FAIL)
        result3 = TestResult("test3", "/api/3", "GET", TestResultStatus.ERROR)

        runner.results = [result1, result2, result3]

        failures = runner.get_failures()
        assert len(failures) == 2
        assert all(r.status in (TestResultStatus.FAIL, TestResultStatus.ERROR) for r in failures)

    @patch("src.test_executor.HTTPClient")
    def test_get_all_results(self, mock_http_client_class):
        """测试获取所有结果"""
        mock_client = Mock()
        runner = BatchRunner(mock_client)

        result1 = TestResult("test1", "/api/1", "GET", TestResultStatus.PASS)
        result2 = TestResult("test2", "/api/2", "GET", TestResultStatus.FAIL)

        runner.results = [result1, result2]

        all_results = runner.get_all_results()
        assert len(all_results) == 2


class TestTestResultStatus:
    """TestResultStatus 枚举测试"""

    def test_status_values(self):
        """测试状态枚举值"""
        assert TestResultStatus.PASS.value == "pass"
        assert TestResultStatus.FAIL.value == "fail"
        assert TestResultStatus.ERROR.value == "error"
        assert TestResultStatus.SKIP.value == "skip"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])