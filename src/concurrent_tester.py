"""
并发测试模块
支持并发发送测试用例，模拟高并发场景，检测接口并发安全性
"""

import time
import threading
import statistics
from typing import Optional, Dict, Any, List, Callable
from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor, as_completed
from enum import Enum

from .test_executor import TestRunner, TestResult, TestResultStatus, HTTPClient


class ConcurrencyLevel(Enum):
    """并发级别枚举"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CUSTOM = "custom"


@dataclass
class ConcurrentTestConfig:
    """并发测试配置"""
    concurrency: int = 10  # 并发数
    requests_per_thread: int = 1  # 每个线程请求数
    delay_between_requests_ms: int = 0  # 请求间延迟（毫秒）
    delay_between_batches_ms: int = 0  # 批次间延迟（毫秒）
    timeout: int = 30  # 超时时间（秒）
    stop_on_error: bool = False  # 遇到错误是否停止


@dataclass
class ConcurrentTestResult:
    """并发测试结果"""
    total_requests: int
    successful_requests: int
    failed_requests: int
    error_requests: int
    total_duration_ms: float
    avg_duration_ms: float
    min_duration_ms: float
    max_duration_ms: float
    std_deviation_ms: float
    median_duration_ms: float
    percentile_95_ms: float
    percentile_99_ms: float
    requests_per_second: float
    thread_results: List[TestResult] = field(default_factory=list)
    error_messages: List[str] = field(default_factory=list)


class ConcurrentTestRunner:
    """并发测试执行器"""

    def __init__(self, http_client: HTTPClient, expected_status_code: int = 200):
        self.http_client = http_client
        self.test_runner = TestRunner(http_client, expected_status_code)
        self.config = ConcurrentTestConfig()
        self.results: List[TestResult] = []
        self._lock = threading.Lock()

    def configure(self, concurrency: int = 10, requests_per_thread: int = 1,
                  delay_between_requests_ms: int = 0, delay_between_batches_ms: int = 0,
                  timeout: int = 30, stop_on_error: bool = False) -> "ConcurrentTestRunner":
        """
        配置并发测试参数

        Args:
            concurrency: 并发数
            requests_per_thread: 每个线程请求数
            delay_between_requests_ms: 请求间延迟（毫秒）
            delay_between_batches_ms: 批次间延迟（毫秒）
            timeout: 超时时间（秒）
            stop_on_error: 遇到错误是否停止

        Returns:
            self
        """
        self.config.concurrency = concurrency
        self.config.requests_per_thread = requests_per_thread
        self.config.delay_between_requests_ms = delay_between_requests_ms
        self.config.delay_between_batches_ms = delay_between_batches_ms
        self.config.timeout = timeout
        self.config.stop_on_error = stop_on_error
        return self

    def run_concurrent(
        self,
        test_cases: List[Dict[str, Any]],
        progress_callback: Optional[Callable[[int, int], None]] = None,
    ) -> ConcurrentTestResult:
        """
        执行并发测试

        Args:
            test_cases: 测试用例列表
            progress_callback: 进度回调函数 (completed, total)

        Returns:
            ConcurrentTestResult 对象
        """
        self.results = []
        total_requests = len(test_cases) * self.config.requests_per_thread

        start_time = time.time()

        with ThreadPoolExecutor(max_workers=self.config.concurrency) as executor:
            futures = []

            for test_case in test_cases:
                for _ in range(self.config.requests_per_thread):
                    future = executor.submit(self._execute_single, test_case)
                    futures.append(future)

            completed = 0
            for future in as_completed(futures):
                result = future.result()
                with self._lock:
                    self.results.append(result)
                completed += 1
                if progress_callback:
                    progress_callback(completed, len(futures))

                if self.config.delay_between_requests_ms > 0:
                    time.sleep(self.config.delay_between_requests_ms / 1000.0)

        total_duration = (time.time() - start_time) * 1000

        return self._build_result(total_duration, total_requests)

    def _execute_single(self, test_case: Dict[str, Any]) -> TestResult:
        """执行单个测试用例"""
        result = self.test_runner.run(
            test_name=test_case.get("name", "unnamed"),
            endpoint=test_case.get("endpoint", "/"),
            method=test_case.get("method", "GET"),
            params=test_case.get("params"),
            json_data=test_case.get("json_data"),
            headers=test_case.get("headers"),
        )

        if self.config.delay_between_requests_ms > 0:
            time.sleep(self.config.delay_between_requests_ms / 1000.0)

        return result

    def _build_result(self, total_duration_ms: float, total_requests: int) -> ConcurrentTestResult:
        """构建并发测试结果"""
        durations = [
            r.duration_ms for r in self.results
            if r.duration_ms is not None and r.status != TestResultStatus.ERROR
        ]

        successful = sum(1 for r in self.results if r.status == TestResultStatus.PASS)
        failed = sum(1 for r in self.results if r.status == TestResultStatus.FAIL)
        errors = sum(1 for r in self.results if r.status == TestResultStatus.ERROR)

        error_messages = [
            r.error_message for r in self.results
            if r.error_message and r.status == TestResultStatus.ERROR
        ]

        avg_duration = statistics.mean(durations) if durations else 0.0
        min_duration = min(durations) if durations else 0.0
        max_duration = max(durations) if durations else 0.0
        std_dev = statistics.stdev(durations) if len(durations) > 1 else 0.0
        median_duration = statistics.median(durations) if durations else 0.0

        sorted_durations = sorted(durations)
        p95_idx = int(len(sorted_durations) * 0.95)
        p99_idx = int(len(sorted_durations) * 0.99)
        percentile_95 = sorted_durations[p95_idx] if sorted_durations else 0.0
        percentile_99 = sorted_durations[p99_idx] if sorted_durations else 0.0

        requests_per_second = (total_requests / total_duration_ms * 1000) if total_duration_ms > 0 else 0.0

        return ConcurrentTestResult(
            total_requests=total_requests,
            successful_requests=successful,
            failed_requests=failed,
            error_requests=errors,
            total_duration_ms=total_duration_ms,
            avg_duration_ms=avg_duration,
            min_duration_ms=min_duration,
            max_duration_ms=max_duration,
            std_deviation_ms=std_dev,
            median_duration_ms=median_duration,
            percentile_95_ms=percentile_95,
            percentile_99_ms=percentile_99,
            requests_per_second=requests_per_second,
            thread_results=self.results,
            error_messages=list(set(error_messages)),
        )

    def run_load_test(
        self,
        endpoint: str,
        method: str = "GET",
        json_data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        concurrency: int = 10,
        duration_seconds: Optional[int] = None,
        max_requests: Optional[int] = None,
    ) -> ConcurrentTestResult:
        """
        运行负载测试

        Args:
            endpoint: 接口路径
            method: HTTP 方法
            json_data: JSON 请求体
            params: 查询参数
            headers: 请求头
            concurrency: 并发数
            duration_seconds: 持续时间（秒），如果指定则持续发送请求直到超时
            max_requests: 最大请求数，如果指定则达到数量后停止

        Returns:
            ConcurrentTestResult 对象
        """
        test_case = {
            "name": f"load_test_{int(time.time())}",
            "endpoint": endpoint,
            "method": method,
            "json_data": json_data,
            "params": params,
            "headers": headers,
        }

        if duration_seconds:
            return self._run_duration_test(test_case, concurrency, duration_seconds)
        elif max_requests:
            return self._run_max_requests_test(test_case, concurrency, max_requests)
        else:
            return self.run_concurrent([test_case])

    def _run_duration_test(
        self,
        test_case: Dict[str, Any],
        concurrency: int,
        duration_seconds: int,
    ) -> ConcurrentTestResult:
        """运行持续负载测试"""
        self.configure(concurrency=concurrency, requests_per_thread=1)
        start_time = time.time()
        results = []
        request_count = 0

        def duration_check():
            return time.time() - start_time < duration_seconds

        with ThreadPoolExecutor(max_workers=concurrency) as executor:
            futures = []

            while duration_check():
                future = executor.submit(self._execute_single, test_case)
                futures.append(future)
                request_count += 1

                if request_count % 100 == 0:
                    time.sleep(0.01)

            for future in as_completed(futures):
                try:
                    result = future.result(timeout=self.config.timeout)
                    results.append(result)
                except Exception:
                    pass

        self.results = results
        total_duration = (time.time() - start_time) * 1000
        return self._build_result(total_duration, len(results))

    def _run_max_requests_test(
        self,
        test_case: Dict[str, Any],
        concurrency: int,
        max_requests: int,
    ) -> ConcurrentTestResult:
        """运行最大请求数限制的负载测试"""
        self.configure(concurrency=concurrency, requests_per_thread=1)
        start_time = time.time()
        results = []
        batch_size = min(concurrency * 2, max_requests)

        with ThreadPoolExecutor(max_workers=concurrency) as executor:
            futures = []

            for _ in range(batch_size):
                if len(futures) >= max_requests:
                    break
                future = executor.submit(self._execute_single, test_case)
                futures.append(future)

            completed = 0
            for future in as_completed(futures):
                try:
                    result = future.result(timeout=self.config.timeout)
                    results.append(result)
                    completed += 1

                    if completed >= max_requests:
                        break

                    new_future = executor.submit(self._execute_single, test_case)
                    futures.append(new_future)
                except Exception:
                    pass

        self.results = results
        total_duration = (time.time() - start_time) * 1000
        return self._build_result(total_duration, len(results))

    def get_thread_safe_results(self) -> List[TestResult]:
        """获取线程安全的结果列表"""
        with self._lock:
            return list(self.results)


class ConcurrencyAnalyzer:
    """并发测试结果分析器"""

    @staticmethod
    def analyze(results: List[TestResult]) -> Dict[str, Any]:
        """
        分析并发测试结果

        Args:
            results: 测试结果列表

        Returns:
            分析结果字典
        """
        if not results:
            return {
                "is_thread_safe": True,
                "error_rate": 0.0,
                "issues": [],
            }

        error_count = sum(1 for r in results if r.status == TestResultStatus.ERROR)
        error_rate = error_count / len(results)

        issues = []

        # 检查是否存在线程安全问题
        status_codes = [r.response_status_code for r in results if r.response_status_code]
        if len(set(status_codes)) > 1:
            issues.append("不同的响应状态码，可能存在并发问题")

        # 检查错误率
        if error_rate > 0.1:
            issues.append(f"错误率较高: {error_rate:.2%}")

        # 检查响应时间方差
        durations = [r.duration_ms for r in results if r.duration_ms]
        if len(durations) > 1:
            std_dev = statistics.stdev(durations)
            mean_duration = statistics.mean(durations)
            if std_dev / mean_duration > 0.5 if mean_duration > 0 else False:
                issues.append("响应时间波动较大，可能存在资源竞争")

        return {
            "is_thread_safe": len(issues) == 0,
            "error_rate": error_rate,
            "issues": issues,
            "total_requests": len(results),
            "error_count": error_count,
        }
