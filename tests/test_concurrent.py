"""
并发测试模块单元测试
"""

import pytest
import time
from unittest.mock import Mock, patch, MagicMock
from concurrent.futures import ThreadPoolExecutor

from src.concurrent_tester import (
    ConcurrentTestConfig,
    ConcurrentTestResult,
    ConcurrentTestRunner,
    ConcurrencyAnalyzer,
    ConcurrencyLevel,
)
from src.test_executor import TestResult, TestResultStatus


class TestConcurrentTestConfig:
    """并发测试配置测试"""

    def test_default_config(self):
        """测试默认配置"""
        config = ConcurrentTestConfig()
        assert config.concurrency == 10
        assert config.requests_per_thread == 1
        assert config.delay_between_requests_ms == 0
        assert config.delay_between_batches_ms == 0
        assert config.timeout == 30
        assert config.stop_on_error is False

    def test_custom_config(self):
        """测试自定义配置"""
        config = ConcurrentTestConfig(
            concurrency=20,
            requests_per_thread=5,
            delay_between_requests_ms=100,
            delay_between_batches_ms=500,
            timeout=60,
            stop_on_error=True,
        )
        assert config.concurrency == 20
        assert config.requests_per_thread == 5
        assert config.delay_between_requests_ms == 100
        assert config.delay_between_batches_ms == 500
        assert config.timeout == 60
        assert config.stop_on_error is True


class TestConcurrentTestResult:
    """并发测试结果测试"""

    def test_result_creation(self):
        """测试结果创建"""
        result = ConcurrentTestResult(
            total_requests=100,
            successful_requests=90,
            failed_requests=8,
            error_requests=2,
            total_duration_ms=1000.0,
            avg_duration_ms=10.0,
            min_duration_ms=5.0,
            max_duration_ms=50.0,
            std_deviation_ms=5.0,
            median_duration_ms=9.0,
            percentile_95_ms=20.0,
            percentile_99_ms=30.0,
            requests_per_second=100.0,
        )
        assert result.total_requests == 100
        assert result.successful_requests == 90
        assert result.failed_requests == 8
        assert result.error_requests == 2
        assert result.total_duration_ms == 1000.0


class TestConcurrentTestRunner:
    """并发测试执行器测试"""

    def test_configure(self):
        """测试配置方法"""
        mock_client = Mock()
        runner = ConcurrentTestRunner(mock_client)
        runner.configure(concurrency=20, requests_per_thread=3)

        assert runner.config.concurrency == 20
        assert runner.config.requests_per_thread == 3

    def test_configure_returns_self(self):
        """测试配置方法返回自身"""
        mock_client = Mock()
        runner = ConcurrentTestRunner(mock_client)
        result = runner.configure(concurrency=15)

        assert result is runner

    @patch("src.concurrent_tester.HTTPClient")
    def test_run_concurrent_single_case(self, mock_http_client):
        """测试单个测试用例的并发执行"""
        mock_client = Mock()
        runner = ConcurrentTestRunner(mock_client)

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.headers = {}
        mock_response.json.return_value = {"success": True}

        mock_client.request.return_value = mock_response

        test_cases = [
            {
                "name": "test_api",
                "endpoint": "/api/test",
                "method": "GET",
            }
        ]

        result = runner.run_concurrent(test_cases)

        assert result.total_requests == 1
        assert len(runner.results) == 1

    @patch("src.concurrent_tester.HTTPClient")
    def test_run_concurrent_multiple_cases(self, mock_http_client):
        """测试多个测试用例的并发执行"""
        mock_client = Mock()
        runner = ConcurrentTestRunner(mock_client)

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.headers = {}
        mock_response.json.return_value = {"success": True}

        mock_client.request.return_value = mock_response

        test_cases = [
            {"name": "test_api_1", "endpoint": "/api/test1", "method": "GET"},
            {"name": "test_api_2", "endpoint": "/api/test2", "method": "GET"},
            {"name": "test_api_3", "endpoint": "/api/test3", "method": "GET"},
        ]

        result = runner.run_concurrent(test_cases)

        assert result.total_requests == 3
        assert len(runner.results) == 3

    @patch("src.concurrent_tester.HTTPClient")
    def test_run_concurrent_with_requests_per_thread(self, mock_http_client):
        """测试每个线程多次请求"""
        mock_client = Mock()
        runner = ConcurrentTestRunner(mock_client)
        runner.configure(concurrency=2, requests_per_thread=3)

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.headers = {}
        mock_response.json.return_value = {"success": True}

        mock_client.request.return_value = mock_response

        test_cases = [{"name": "test_api", "endpoint": "/api/test", "method": "GET"}]

        result = runner.run_concurrent(test_cases)

        assert result.total_requests == 3  # 1 case * 3 requests_per_thread

    @patch("src.concurrent_tester.HTTPClient")
    def test_run_concurrent_progress_callback(self, mock_http_client):
        """测试进度回调"""
        mock_client = Mock()
        runner = ConcurrentTestRunner(mock_client)

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.headers = {}
        mock_response.json.return_value = {"success": True}

        mock_client.request.return_value = mock_response

        test_cases = [
            {"name": "test_api_1", "endpoint": "/api/test1", "method": "GET"},
            {"name": "test_api_2", "endpoint": "/api/test2", "method": "GET"},
        ]

        progress_calls = []

        def progress_callback(completed, total):
            progress_calls.append((completed, total))

        result = runner.run_concurrent(test_cases, progress_callback=progress_callback)

        assert len(progress_calls) == 2

    @patch("src.concurrent_tester.HTTPClient")
    def test_run_concurrent_error_handling(self, mock_http_client):
        """测试并发执行错误处理"""
        mock_client = Mock()
        runner = ConcurrentTestRunner(mock_client)

        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.headers = {}
        mock_response.json.return_value = {"error": "Internal Server Error"}

        mock_client.request.return_value = mock_response

        test_cases = [
            {"name": "test_api", "endpoint": "/api/test", "method": "GET", "expected_status": 500}
        ]

        result = runner.run_concurrent(test_cases)

        assert result.failed_requests > 0 or result.error_requests > 0

    @patch("src.concurrent_tester.HTTPClient")
    def test_build_result_statistics(self, mock_http_client):
        """测试结果统计计算"""
        mock_client = Mock()
        runner = ConcurrentTestRunner(mock_client)

        # 模拟一些结果
        runner.results = [
            Mock(duration_ms=10.0, status=TestResultStatus.PASS, response_status_code=200, error_message=None),
            Mock(duration_ms=20.0, status=TestResultStatus.PASS, response_status_code=200, error_message=None),
            Mock(duration_ms=15.0, status=TestResultStatus.PASS, response_status_code=200, error_message=None),
        ]

        result = runner._build_result(1000.0, 3)

        assert result.total_requests == 3
        assert result.avg_duration_ms == pytest.approx(15.0, rel=0.01)
        assert result.min_duration_ms == 10.0
        assert result.max_duration_ms == 20.0


class TestConcurrencyAnalyzer:
    """并发分析器测试"""

    def test_analyze_empty_results(self):
        """测试空结果分析"""
        result = ConcurrencyAnalyzer.analyze([])

        assert result["is_thread_safe"] is True
        assert result["error_rate"] == 0.0
        assert result["issues"] == []

    def test_analyze_all_pass(self):
        """测试全部通过的结果分析"""
        results = [
            TestResult(
                test_name="test1",
                endpoint="/api/test",
                method="GET",
                status=TestResultStatus.PASS,
                response_status_code=200,
                duration_ms=10.0,
            ),
            TestResult(
                test_name="test2",
                endpoint="/api/test",
                method="GET",
                status=TestResultStatus.PASS,
                response_status_code=200,
                duration_ms=12.0,
            ),
        ]

        result = ConcurrencyAnalyzer.analyze(results)

        assert result["is_thread_safe"] is True
        assert result["error_rate"] == 0.0

    def test_analyze_with_errors(self):
        """测试有错误的结果分析"""
        results = [
            TestResult(
                test_name="test1",
                endpoint="/api/test",
                method="GET",
                status=TestResultStatus.PASS,
                response_status_code=200,
                duration_ms=10.0,
            ),
            TestResult(
                test_name="test2",
                endpoint="/api/test",
                method="GET",
                status=TestResultStatus.ERROR,
                response_status_code=None,
                duration_ms=None,
                error_message="Connection timeout",
            ),
        ]

        result = ConcurrencyAnalyzer.analyze(results)

        assert result["is_thread_safe"] is False
        assert result["error_rate"] == pytest.approx(0.5, rel=0.01)
        assert len(result["issues"]) > 0

    def test_analyze_different_status_codes(self):
        """测试不同状态码分析"""
        results = [
            TestResult(
                test_name="test1",
                endpoint="/api/test",
                method="GET",
                status=TestResultStatus.PASS,
                response_status_code=200,
                duration_ms=10.0,
            ),
            TestResult(
                test_name="test2",
                endpoint="/api/test",
                method="GET",
                status=TestResultStatus.FAIL,
                response_status_code=500,
                duration_ms=10.0,
            ),
        ]

        result = ConcurrencyAnalyzer.analyze(results)

        assert "不同的响应状态码" in result["issues"][0]

    def test_analyze_high_error_rate(self):
        """测试高错误率分析"""
        results = [
            TestResult(
                test_name=f"test{i}",
                endpoint="/api/test",
                method="GET",
                status=TestResultStatus.ERROR,
                response_status_code=None,
                duration_ms=None,
                error_message="Timeout",
            )
            for i in range(20)
        ]

        result = ConcurrencyAnalyzer.analyze(results)

        assert result["error_rate"] == 1.0
        assert any("错误率较高" in issue for issue in result["issues"])

    def test_analyze_response_time_variance(self):
        """测试响应时间方差分析"""
        results = [
            TestResult(
                test_name=f"test{i}",
                endpoint="/api/test",
                method="GET",
                status=TestResultStatus.PASS,
                response_status_code=200,
                duration_ms=duration,
            )
            for i, duration in enumerate([10.0, 100.0, 10.0, 100.0, 10.0])
        ]

        result = ConcurrencyAnalyzer.analyze(results)

        assert len(result["issues"]) > 0

    def test_analyze_total_requests(self):
        """测试总请求数统计"""
        results = [
            TestResult(
                test_name=f"test{i}",
                endpoint="/api/test",
                method="GET",
                status=TestResultStatus.PASS,
                response_status_code=200,
                duration_ms=10.0,
            )
            for i in range(15)
        ]

        result = ConcurrencyAnalyzer.analyze(results)

        assert result["total_requests"] == 15
        assert result["error_count"] == 0


class TestConcurrencyLevel:
    """并发级别枚举测试"""

    def test_concurrency_levels(self):
        """测试并发级别定义"""
        assert ConcurrencyLevel.LOW.value == "low"
        assert ConcurrencyLevel.MEDIUM.value == "medium"
        assert ConcurrencyLevel.HIGH.value == "high"
        assert ConcurrencyLevel.CUSTOM.value == "custom"


class TestThreadSafety:
    """线程安全测试"""

    @patch("src.concurrent_tester.HTTPClient")
    def test_concurrent_execution_thread_safety(self, mock_http_client):
        """测试并发执行的线程安全性"""
        mock_client = Mock()
        runner = ConcurrentTestRunner(mock_client)

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.headers = {}
        mock_response.json.return_value = {"success": True}

        mock_client.request.return_value = mock_response

        test_cases = [
            {"name": f"test_api_{i}", "endpoint": "/api/test", "method": "GET"}
            for i in range(20)
        ]

        result = runner.run_concurrent(test_cases)

        # 验证结果数量正确
        assert len(runner.results) == 20

        # 验证结果列表是线程安全的（所有结果都被记录）
        assert result.total_requests == 20

    @patch("src.concurrent_tester.HTTPClient")
    def test_results_are_appended_correctly(self, mock_http_client):
        """测试结果正确追加"""
        mock_client = Mock()
        runner = ConcurrentTestRunner(mock_client)

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.headers = {}
        mock_response.json.return_value = {"success": True}

        mock_client.request.return_value = mock_response

        test_cases = [
            {"name": "test_api_1", "endpoint": "/api/test1", "method": "GET"},
            {"name": "test_api_2", "endpoint": "/api/test2", "method": "GET"},
            {"name": "test_api_3", "endpoint": "/api/test3", "method": "GET"},
        ]

        result = runner.run_concurrent(test_cases)

        # 验证每个测试用例都有对应的结果
        result_names = {r.test_name for r in runner.results}
        expected_names = {"test_api_1", "test_api_2", "test_api_3"}
        assert result_names == expected_names


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
