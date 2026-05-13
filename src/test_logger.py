"""
测试日志模块
记录每个测试用例的请求、响应、耗时，支持日志查询与重放
"""

import json
import time
from pathlib import Path
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field, asdict
from enum import Enum
from datetime import datetime

from test_executor import TestResult, TestResultStatus


class LogLevel(Enum):
    """日志级别"""
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


@dataclass
class TestLogEntry:
    """测试日志条目"""
    timestamp: str
    test_name: str
    endpoint: str
    method: str
    request_data: Optional[Dict[str, Any]] = None
    response_status_code: Optional[int] = None
    response_body: Optional[Dict[str, Any]] = None
    duration_ms: Optional[float] = None
    result: str = "unknown"
    error_message: Optional[str] = None
    level: str = LogLevel.INFO.value

    @classmethod
    def from_test_result(cls, result: TestResult, level: str = LogLevel.INFO.value) -> 'TestLogEntry':
        """从 TestResult 创建日志条目"""
        return cls(
            timestamp=result.timestamp,
            test_name=result.test_name,
            endpoint=result.endpoint,
            method=result.method,
            request_data=result.request_data,
            response_status_code=result.response_status_code,
            response_body=result.response_body,
            duration_ms=result.duration_ms,
            result=result.status.value,
            error_message=result.error_message,
            level=level
        )

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TestLogEntry':
        """从字典创建"""
        return cls(**data)


class TestLogger:
    """测试日志记录器"""

    def __init__(self, log_dir: str = "logs", log_file: Optional[str] = None):
        """
        初始化日志记录器

        Args:
            log_dir: 日志目录
            log_file: 日志文件名（不含路径），默认为 test_logs_{timestamp}.json
        """
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)

        if log_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            log_file = f"test_logs_{timestamp}.json"

        self.log_file = self.log_dir / log_file
        self._entries: List[TestLogEntry] = []
        self._load_existing_logs()

    def _load_existing_logs(self):
        """加载已存在的日志文件"""
        if self.log_file.exists():
            try:
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        self._entries = [TestLogEntry.from_dict(entry) for entry in data]
                    elif isinstance(data, dict) and 'entries' in data:
                        self._entries = [TestLogEntry.from_dict(entry) for entry in data['entries']]
            except (json.JSONDecodeError, KeyError):
                pass

    def log(self, entry: TestLogEntry):
        """
        记录一条测试日志

        Args:
            entry: 日志条目
        """
        self._entries.append(entry)
        self._flush_to_file()

    def log_from_result(self, result: TestResult, level: Optional[str] = None):
        """
        从 TestResult 直接记录日志

        Args:
            result: 测试结果
            level: 日志级别
        """
        if level is None:
            if result.status == TestResultStatus.ERROR:
                level = LogLevel.ERROR.value
            elif result.status == TestResultStatus.FAIL:
                level = LogLevel.WARNING.value
            else:
                level = LogLevel.INFO.value

        entry = TestLogEntry.from_test_result(result, level)
        self.log(entry)

    def _flush_to_file(self):
        """将日志写入文件"""
        data = {
            "created_at": datetime.now().isoformat(),
            "total_entries": len(self._entries),
            "entries": [entry.to_dict() for entry in self._entries]
        }
        with open(self.log_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def query(
        self,
        endpoint: Optional[str] = None,
        method: Optional[str] = None,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None,
        result: Optional[str] = None,
        level: Optional[str] = None,
    ) -> List[TestLogEntry]:
        """
        查询日志

        Args:
            endpoint: 按接口路径过滤
            method: 按 HTTP 方法过滤
            start_time: 按开始时间过滤（ISO 格式字符串）
            end_time: 按结束时间过滤（ISO 格式字符串）
            result: 按测试结果过滤（pass/fail/error）
            level: 按日志级别过滤

        Returns:
            符合条件的日志条目列表
        """
        filtered = self._entries

        if endpoint:
            filtered = [e for e in filtered if endpoint.lower() in e.endpoint.lower()]

        if method:
            filtered = [e for e in filtered if e.method.upper() == method.upper()]

        if start_time:
            filtered = [e for e in filtered if e.timestamp >= start_time]

        if end_time:
            filtered = [e for e in filtered if e.timestamp <= end_time]

        if result:
            filtered = [e for e in filtered if e.result == result]

        if level:
            filtered = [e for e in filtered if e.level == level]

        return filtered

    def get_failures(self) -> List[TestLogEntry]:
        """获取所有失败的测试日志"""
        return self.query(result="fail")

    def get_errors(self) -> List[TestLogEntry]:
        """获取所有错误的测试日志"""
        return self.query(result="error")

    def get_endpoint_logs(self, endpoint: str) -> List[TestLogEntry]:
        """获取指定端点的所有日志"""
        return self.query(endpoint=endpoint)

    def get_summary(self) -> Dict[str, Any]:
        """获取日志摘要"""
        total = len(self._entries)
        passed = len(self.query(result="pass"))
        failed = len(self.query(result="fail"))
        errors = len(self.query(result="error"))

        durations = [e.duration_ms for e in self._entries if e.duration_ms is not None]
        avg_duration = sum(durations) / len(durations) if durations else 0.0

        return {
            "total_entries": total,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "pass_rate": round(passed / total * 100, 2) if total > 0 else 0.0,
            "avg_duration_ms": round(avg_duration, 2),
            "log_file": str(self.log_file)
        }

    def export_to_json(self, output_file: Optional[str] = None) -> str:
        """
        导出日志为 JSON 文件

        Args:
            output_file: 输出文件路径（可选）

        Returns:
            导出文件路径
        """
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"test_logs_export_{timestamp}.json"

        output_path = Path(output_file)
        data = {
            "exported_at": datetime.now().isoformat(),
            "total_entries": len(self._entries),
            "entries": [entry.to_dict() for entry in self._entries]
        }

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        return str(output_path)

    def clear(self):
        """清空日志"""
        self._entries = []
        if self.log_file.exists():
            self.log_file.unlink()

    def get_all_entries(self) -> List[TestLogEntry]:
        """获取所有日志条目"""
        return self._entries

    def replay(self, index: int) -> Optional[TestLogEntry]:
        """
        获取指定索引的日志条目（用于重放）

        Args:
            index: 日志条目索引

        Returns:
            日志条目，如果索引无效返回 None
        """
        if 0 <= index < len(self._entries):
            return self._entries[index]
        return None