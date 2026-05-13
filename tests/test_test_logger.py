"""
测试日志模块单元测试
"""

import pytest
import json
import time
from pathlib import Path
from datetime import datetime

import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from test_logger import TestLogger, TestLogEntry, LogLevel
from test_executor import TestResult, TestResultStatus


class TestTestLogEntry:
    """TestLogEntry 单元测试"""

    def test_from_dict(self):
        """测试从字典创建日志条目"""
        data = {
            "timestamp": "2024-01-01 12:00:00",
            "test_name": "test_01",
            "endpoint": "/api/test",
            "method": "POST",
            "request_data": {"key": "value"},
            "response_status_code": 200,
            "response_body": {"result": "ok"},
            "duration_ms": 100.0,
            "result": "pass",
            "error_message": None,
            "level": "info"
        }
        entry = TestLogEntry.from_dict(data)
        assert entry.test_name == "test_01"
        assert entry.endpoint == "/api/test"
        assert entry.method == "POST"
        assert entry.response_status_code == 200

    def test_to_dict(self):
        """测试转换为字典"""
        entry = TestLogEntry(
            timestamp="2024-01-01 12:00:00",
            test_name="test_01",
            endpoint="/api/test",
            method="POST",
            request_data={"key": "value"},
            response_status_code=200,
            response_body={"result": "ok"},
            duration_ms=100.0,
            result="pass",
            error_message=None,
            level="info"
        )
        d = entry.to_dict()
        assert d["test_name"] == "test_01"
        assert d["endpoint"] == "/api/test"
        assert d["result"] == "pass"


class TestTestLogger:
    """TestLogger 单元测试"""

    def test_init_creates_log_dir(self, tmp_path):
        """测试初始化创建日志目录"""
        logger = TestLogger(log_dir=str(tmp_path / "logs"))
        assert logger.log_dir.exists()
        assert logger.log_file.parent == tmp_path / "logs"

    def test_init_with_custom_log_file(self, tmp_path):
        """测试自定义日志文件名"""
        logger = TestLogger(log_dir=str(tmp_path), log_file="custom_log.json")
        assert logger.log_file.name == "custom_log.json"

    def test_init_creates_log_file(self, tmp_path):
        """测试初始化创建日志文件（首次写入时创建）"""
        logger = TestLogger(log_dir=str(tmp_path))
        # 日志文件在首次写入时才创建
        assert logger.log_file.parent.exists()
        # 写入一条日志后文件才会被创建
        entry = TestLogEntry(
            timestamp="2024-01-01 12:00:00",
            test_name="test_01",
            endpoint="/api/test",
            method="POST",
            response_status_code=200,
            result="pass",
            level="info"
        )
        logger.log(entry)
        assert logger.log_file.exists()

    def test_log_entry(self, tmp_path):
        """测试记录日志条目"""
        logger = TestLogger(log_dir=str(tmp_path))

        entry = TestLogEntry(
            timestamp="2024-01-01 12:00:00",
            test_name="test_01",
            endpoint="/api/test",
            method="POST",
            request_data={"key": "value"},
            response_status_code=200,
            response_body={"result": "ok"},
            duration_ms=100.0,
            result="pass",
            error_message=None,
            level="info"
        )

        logger.log(entry)
        assert len(logger._entries) == 1
        assert logger._entries[0].test_name == "test_01"

    def test_log_from_result(self, tmp_path):
        """测试从 TestResult 记录日志"""
        logger = TestLogger(log_dir=str(tmp_path))

        result = TestResult(
            test_name="test_from_result",
            endpoint="/api/test",
            method="POST",
            status=TestResultStatus.PASS,
            request_data={"key": "value"},
            response_status_code=200,
            response_body={"result": "ok"},
            duration_ms=50.0,
            error_message=None,
            timestamp="2024-01-01 12:00:00"
        )

        logger.log_from_result(result)
        assert len(logger._entries) == 1
        assert logger._entries[0].test_name == "test_from_result"
        assert logger._entries[0].result == "pass"

    def test_log_from_result_error(self, tmp_path):
        """测试从错误 TestResult 记录日志（级别应为 ERROR）"""
        logger = TestLogger(log_dir=str(tmp_path))

        result = TestResult(
            test_name="test_error",
            endpoint="/api/test",
            method="POST",
            status=TestResultStatus.ERROR,
            request_data={"key": "value"},
            response_status_code=500,
            response_body={"error": "server error"},
            duration_ms=1000.0,
            error_message="Connection timeout",
            timestamp="2024-01-01 12:00:00"
        )

        logger.log_from_result(result)
        assert len(logger._entries) == 1
        assert logger._entries[0].level == LogLevel.ERROR.value

    def test_query_by_endpoint(self, tmp_path):
        """测试按端点查询日志"""
        logger = TestLogger(log_dir=str(tmp_path))

        for i in range(3):
            entry = TestLogEntry(
                timestamp="2024-01-01 12:00:00",
                test_name=f"test_{i}",
                endpoint=f"/api/test/{i}",
                method="POST",
                response_status_code=200,
                result="pass",
                level="info"
            )
            logger.log(entry)

        results = logger.query(endpoint="/api/test")
        assert len(results) == 3

    def test_query_by_method(self, tmp_path):
        """测试按 HTTP 方法查询日志"""
        logger = TestLogger(log_dir=str(tmp_path))

        entry1 = TestLogEntry(
            timestamp="2024-01-01 12:00:00",
            test_name="get_test",
            endpoint="/api/test",
            method="GET",
            response_status_code=200,
            result="pass",
            level="info"
        )
        entry2 = TestLogEntry(
            timestamp="2024-01-01 12:01:00",
            test_name="post_test",
            endpoint="/api/test",
            method="POST",
            response_status_code=200,
            result="pass",
            level="info"
        )

        logger.log(entry1)
        logger.log(entry2)

        results = logger.query(method="GET")
        assert len(results) == 1
        assert results[0].method == "GET"

    def test_query_by_result(self, tmp_path):
        """测试按结果查询日志"""
        logger = TestLogger(log_dir=str(tmp_path))

        for i, result_status in enumerate(["pass", "fail", "pass", "error"]):
            entry = TestLogEntry(
                timestamp="2024-01-01 12:00:00",
                test_name=f"test_{i}",
                endpoint="/api/test",
                method="POST",
                response_status_code=200 if result_status == "pass" else 400,
                result=result_status,
                level="info"
            )
            logger.log(entry)

        failures = logger.query(result="fail")
        assert len(failures) == 1

        errors = logger.query(result="error")
        assert len(errors) == 1

    def test_query_by_level(self, tmp_path):
        """测试按日志级别查询"""
        logger = TestLogger(log_dir=str(tmp_path))

        entry1 = TestLogEntry(
            timestamp="2024-01-01 12:00:00",
            test_name="info_test",
            endpoint="/api/test",
            method="POST",
            response_status_code=200,
            result="pass",
            level="info"
        )
        entry2 = TestLogEntry(
            timestamp="2024-01-01 12:01:00",
            test_name="error_test",
            endpoint="/api/test",
            method="POST",
            response_status_code=500,
            result="error",
            level="error"
        )

        logger.log(entry1)
        logger.log(entry2)

        error_logs = logger.query(level="error")
        assert len(error_logs) == 1
        assert error_logs[0].test_name == "error_test"

    def test_get_failures(self, tmp_path):
        """测试获取失败日志"""
        logger = TestLogger(log_dir=str(tmp_path))

        for result_status in ["pass", "fail", "pass", "fail"]:
            entry = TestLogEntry(
                timestamp="2024-01-01 12:00:00",
                test_name="test",
                endpoint="/api/test",
                method="POST",
                response_status_code=200,
                result=result_status,
                level="warning"
            )
            logger.log(entry)

        failures = logger.get_failures()
        assert len(failures) == 2

    def test_get_errors(self, tmp_path):
        """测试获取错误日志"""
        logger = TestLogger(log_dir=str(tmp_path))

        for result_status in ["pass", "error", "error"]:
            entry = TestLogEntry(
                timestamp="2024-01-01 12:00:00",
                test_name="test",
                endpoint="/api/test",
                method="POST",
                response_status_code=500,
                result=result_status,
                level="error"
            )
            logger.log(entry)

        errors = logger.get_errors()
        assert len(errors) == 2

    def test_get_endpoint_logs(self, tmp_path):
        """测试获取指定端点的日志"""
        logger = TestLogger(log_dir=str(tmp_path))

        endpoints = ["/api/test", "/api/user", "/api/test", "/api/test"]
        for i, ep in enumerate(endpoints):
            entry = TestLogEntry(
                timestamp="2024-01-01 12:00:00",
                test_name=f"test_{i}",
                endpoint=ep,
                method="POST",
                response_status_code=200,
                result="pass",
                level="info"
            )
            logger.log(entry)

        logs = logger.get_endpoint_logs("/api/test")
        assert len(logs) == 3

    def test_get_summary(self, tmp_path):
        """测试获取日志摘要"""
        logger = TestLogger(log_dir=str(tmp_path))

        for result_status, duration in [("pass", 50.0), ("fail", 100.0), ("pass", 75.0), ("error", 200.0)]:
            entry = TestLogEntry(
                timestamp="2024-01-01 12:00:00",
                test_name="test",
                endpoint="/api/test",
                method="POST",
                response_status_code=200,
                duration_ms=duration,
                result=result_status,
                level="info"
            )
            logger.log(entry)

        summary = logger.get_summary()
        assert summary["total_entries"] == 4
        assert summary["passed"] == 2
        assert summary["failed"] == 1
        assert summary["errors"] == 1
        assert summary["avg_duration_ms"] == 106.25

    def test_export_to_json(self, tmp_path):
        """测试导出 JSON"""
        logger = TestLogger(log_dir=str(tmp_path))

        entry = TestLogEntry(
            timestamp="2024-01-01 12:00:00",
            test_name="test_export",
            endpoint="/api/test",
            method="POST",
            response_status_code=200,
            result="pass",
            level="info"
        )
        logger.log(entry)

        output_path = logger.export_to_json()
        assert Path(output_path).exists()

        with open(output_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            assert data["total_entries"] == 1
            assert data["entries"][0]["test_name"] == "test_export"

    def test_clear(self, tmp_path):
        """测试清空日志"""
        logger = TestLogger(log_dir=str(tmp_path))

        entry = TestLogEntry(
            timestamp="2024-01-01 12:00:00",
            test_name="test_clear",
            endpoint="/api/test",
            method="POST",
            response_status_code=200,
            result="pass",
            level="info"
        )
        logger.log(entry)
        assert len(logger._entries) == 1

        logger.clear()
        assert len(logger._entries) == 0

    def test_get_all_entries(self, tmp_path):
        """测试获取所有日志条目"""
        logger = TestLogger(log_dir=str(tmp_path))

        for i in range(5):
            entry = TestLogEntry(
                timestamp="2024-01-01 12:00:00",
                test_name=f"test_{i}",
                endpoint="/api/test",
                method="POST",
                response_status_code=200,
                result="pass",
                level="info"
            )
            logger.log(entry)

        all_entries = logger.get_all_entries()
        assert len(all_entries) == 5

    def test_replay(self, tmp_path):
        """测试重放指定索引的日志"""
        logger = TestLogger(log_dir=str(tmp_path))

        for i in range(3):
            entry = TestLogEntry(
                timestamp="2024-01-01 12:00:00",
                test_name=f"test_{i}",
                endpoint="/api/test",
                method="POST",
                response_status_code=200,
                result="pass",
                level="info"
            )
            logger.log(entry)

        replayed = logger.replay(1)
        assert replayed is not None
        assert replayed.test_name == "test_1"

    def test_replay_invalid_index(self, tmp_path):
        """测试重放无效索引"""
        logger = TestLogger(log_dir=str(tmp_path))

        entry = TestLogEntry(
            timestamp="2024-01-01 12:00:00",
            test_name="test",
            endpoint="/api/test",
            method="POST",
            response_status_code=200,
            result="pass",
            level="info"
        )
        logger.log(entry)

        assert logger.replay(-1) is None
        assert logger.replay(10) is None

    def test_persistence(self, tmp_path):
        """测试日志持久化到文件"""
        log_dir = tmp_path / "logs"
        logger1 = TestLogger(log_dir=str(log_dir), log_file="test_persist.json")

        entry = TestLogEntry(
            timestamp="2024-01-01 12:00:00",
            test_name="persist_test",
            endpoint="/api/test",
            method="POST",
            response_status_code=200,
            result="pass",
            level="info"
        )
        logger1.log(entry)

        logger2 = TestLogger(log_dir=str(log_dir), log_file="test_persist.json")
        assert len(logger2._entries) == 1
        assert logger2._entries[0].test_name == "persist_test"

    def test_query_by_time_range(self, tmp_path):
        """测试按时间范围查询"""
        logger = TestLogger(log_dir=str(tmp_path))

        timestamps = ["2024-01-01 10:00:00", "2024-01-01 12:00:00", "2024-01-01 14:00:00", "2024-01-01 16:00:00"]
        for ts in timestamps:
            entry = TestLogEntry(
                timestamp=ts,
                test_name="time_test",
                endpoint="/api/test",
                method="POST",
                response_status_code=200,
                result="pass",
                level="info"
            )
            logger.log(entry)

        results = logger.query(start_time="2024-01-01 11:00:00", end_time="2024-01-01 15:00:00")
        assert len(results) == 2


class TestLogLevel:
    """LogLevel 枚举测试"""

    def test_log_levels(self):
        """测试日志级别枚举值"""
        assert LogLevel.DEBUG.value == "debug"
        assert LogLevel.INFO.value == "info"
        assert LogLevel.WARNING.value == "warning"
        assert LogLevel.ERROR.value == "error"