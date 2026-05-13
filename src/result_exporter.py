"""
测试结果导出模块
支持将测试结果导出为 JSON/CSV 格式，便于第三方分析
"""

import json
import csv
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import asdict


class ResultExporter:
    """测试结果导出器"""

    def __init__(self, test_results: List[Any], vuln_report: Optional[Any] = None,
                 coverage_report: Optional[Dict[str, Any]] = None):
        """
        初始化导出器

        Args:
            test_results: 测试结果列表
            vuln_report: 漏洞报告（可选）
            coverage_report: 覆盖率报告（可选）
        """
        self.test_results = test_results
        self.vuln_report = vuln_report
        self.coverage_report = coverage_report

    def export_json(self, output_file: str) -> None:
        """
        导出为 JSON 格式

        Args:
            output_file: 输出文件路径
        """
        data = {
            "test_results": [],
            "summary": self._get_summary(),
        }

        # 导出测试结果
        for result in self.test_results:
            result_dict = {
                "test_name": result.test_name,
                "endpoint": result.endpoint,
                "method": result.method,
                "status": result.status.value if hasattr(result.status, 'value') else str(result.status),
                "response_status_code": result.response_status_code,
                "response_body": result.response_body,
                "duration_ms": result.duration_ms,
                "error_message": result.error_message,
                "timestamp": result.timestamp,
            }
            data["test_results"].append(result_dict)

        # 导出漏洞报告
        if self.vuln_report:
            data["vulnerabilities"] = {
                "total": self.vuln_report.total_tests,
                "high": self.vuln_report.high_count,
                "medium": self.vuln_report.medium_count,
                "low": self.vuln_report.low_count,
                "details": [
                    {
                        "type": v.vuln_type.value if hasattr(v.vuln_type, 'value') else str(v.vuln_type),
                        "severity": v.severity.value if hasattr(v.severity, 'value') else str(v.severity),
                        "endpoint": v.endpoint,
                        "method": v.method,
                        "parameter": v.parameter,
                        "description": v.description,
                        "evidence": v.evidence,
                        "suggestion": v.suggestion,
                    }
                    for v in self.vuln_report.vulnerabilities
                ]
            }

        # 导出覆盖率报告
        if self.coverage_report:
            data["coverage"] = self.coverage_report

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def export_csv(self, output_file: str) -> None:
        """
        导出为 CSV 格式（测试结果）

        Args:
            output_file: 输出文件路径
        """
        with open(output_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)

            # 写入表头
            writer.writerow([
                "Test Name", "Endpoint", "Method", "Status",
                "Response Status Code", "Duration (ms)",
                "Error Message", "Timestamp"
            ])

            # 写入数据
            for result in self.test_results:
                writer.writerow([
                    result.test_name,
                    result.endpoint,
                    result.method,
                    result.status.value if hasattr(result.status, 'value') else str(result.status),
                    result.response_status_code or "",
                    result.duration_ms or "",
                    result.error_message or "",
                    result.timestamp,
                ])

    def export_summary(self, output_file: str) -> None:
        """
        导出摘要报告（JSON 格式）

        Args:
            output_file: 输出文件路径
        """
        data = self._get_summary()

        # 添加漏洞摘要
        if self.vuln_report:
            data["vulnerabilities"] = {
                "total": self.vuln_report.total_tests,
                "high": self.vuln_report.high_count,
                "medium": self.vuln_report.medium_count,
                "low": self.vuln_report.low_count,
                "pass": self.vuln_report.total_tests - self.vuln_report.high_count -
                        self.vuln_report.medium_count - self.vuln_report.low_count
            }

        # 添加覆盖率摘要
        if self.coverage_report:
            data["coverage"] = self.coverage_report

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _get_summary(self) -> Dict[str, Any]:
        """获取测试摘要"""
        total = len(self.test_results)
        passed = 0
        failed = 0
        errors = 0

        for result in self.test_results:
            status = result.status.value if hasattr(result.status, 'value') else str(result.status)
            if status == "pass":
                passed += 1
            elif status == "fail":
                failed += 1
            elif status == "error":
                errors += 1

        durations = [r.duration_ms for r in self.test_results if r.duration_ms is not None]
        avg_duration = sum(durations) / len(durations) if durations else 0.0

        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "pass_rate": round(passed / total * 100, 2) if total > 0 else 0.0,
            "avg_duration_ms": round(avg_duration, 2),
        }


def export_json(test_results: List[Any], output_file: str,
                vuln_report: Optional[Any] = None,
                coverage_report: Optional[Dict[str, Any]] = None) -> None:
    """
    导出测试结果为 JSON（便捷函数）

    Args:
        test_results: 测试结果列表
        output_file: 输出文件路径
        vuln_report: 漏洞报告（可选）
        coverage_report: 覆盖率报告（可选）
    """
    exporter = ResultExporter(test_results, vuln_report, coverage_report)
    exporter.export_json(output_file)


def export_csv(test_results: List[Any], output_file: str) -> None:
    """
    导出测试结果为 CSV（便捷函数）

    Args:
        test_results: 测试结果列表
        output_file: 输出文件路径
    """
    exporter = ResultExporter(test_results)
    exporter.export_csv(output_file)


def export_summary(test_results: List[Any], output_file: str,
                    vuln_report: Optional[Any] = None,
                    coverage_report: Optional[Dict[str, Any]] = None) -> None:
    """
    导出测试摘要报告（便捷函数）

    Args:
        test_results: 测试结果列表
        output_file: 输出文件路径
        vuln_report: 漏洞报告（可选）
        coverage_report: 覆盖率报告（可选）
    """
    exporter = ResultExporter(test_results, vuln_report, coverage_report)
    exporter.export_summary(output_file)