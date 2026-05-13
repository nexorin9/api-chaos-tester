"""
测试结果导出模块单元测试
"""

import pytest
import json
import csv
import os
from pathlib import Path
from src.result_exporter import ResultExporter, export_json, export_csv, export_summary
from src.test_executor import TestResult, TestResultStatus


class TestResultExporter:
    """ResultExporter 测试类"""

    def _create_mock_test_results(self):
        """创建模拟测试结果"""
        results = []
        for i in range(3):
            result = TestResult(
                test_name=f"test_case_{i}",
                endpoint=f"/api/endpoint_{i}",
                method="POST",
                status=TestResultStatus.PASS if i == 0 else TestResultStatus.FAIL,
                response_status_code=200 if i == 0 else 400,
                response_body={"result": "ok"} if i == 0 else {"error": "bad request"},
                duration_ms=100.5 + i * 10,
                error_message=None if i == 0 else "Invalid parameter",
                timestamp="2024-01-01 10:00:00"
            )
            results.append(result)
        return results

    def test_export_json_basic(self, tmp_path):
        """测试基本 JSON 导出"""
        results = self._create_mock_test_results()
        output_file = tmp_path / "results.json"

        exporter = ResultExporter(results)
        exporter.export_json(str(output_file))

        assert output_file.exists()

        with open(output_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert "test_results" in data
        assert len(data["test_results"]) == 3
        assert data["summary"]["total"] == 3
        assert data["summary"]["passed"] == 1

    def test_export_json_with_vuln_report(self, tmp_path):
        """测试带漏洞报告的 JSON 导出"""
        from src.vulnerability_detector import VulnerabilityReport, Vulnerability, VulnerabilityType, Severity

        results = self._create_mock_test_results()
        vuln_report = VulnerabilityReport(total_tests=5)
        vuln_report.add_vulnerability(Vulnerability(
            vuln_type=VulnerabilityType.SQL_INJECTION,
            severity=Severity.HIGH,
            endpoint="/api/test",
            method="POST",
            description="SQL injection detected"
        ))

        output_file = tmp_path / "results_with_vuln.json"
        exporter = ResultExporter(results, vuln_report)
        exporter.export_json(str(output_file))

        assert output_file.exists()

        with open(output_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert "vulnerabilities" in data
        assert data["vulnerabilities"]["high"] == 1

    def test_export_json_with_coverage_report(self, tmp_path):
        """测试带覆盖率报告的 JSON 导出"""
        results = self._create_mock_test_results()
        coverage_report = {
            "endpoint_coverage": {"total": 10, "covered": 7, "coverage_rate": 70.0},
            "parameter_coverage": {"total": 20, "covered": 15, "coverage_rate": 75.0}
        }

        output_file = tmp_path / "results_with_coverage.json"
        exporter = ResultExporter(results, coverage_report=coverage_report)
        exporter.export_json(str(output_file))

        assert output_file.exists()

        with open(output_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert "coverage" in data
        assert data["coverage"]["endpoint_coverage"]["coverage_rate"] == 70.0

    def test_export_csv_basic(self, tmp_path):
        """测试基本 CSV 导出"""
        results = self._create_mock_test_results()
        output_file = tmp_path / "results.csv"

        exporter = ResultExporter(results)
        exporter.export_csv(str(output_file))

        assert output_file.exists()

        with open(output_file, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            rows = list(reader)

        assert len(rows) == 4  # 1 header + 3 data rows
        assert rows[0] == ["Test Name", "Endpoint", "Method", "Status",
                          "Response Status Code", "Duration (ms)",
                          "Error Message", "Timestamp"]
        assert rows[1][0] == "test_case_0"
        assert rows[1][3] == "pass"

    def test_export_summary_basic(self, tmp_path):
        """测试摘要导出"""
        results = self._create_mock_test_results()
        output_file = tmp_path / "summary.json"

        exporter = ResultExporter(results)
        exporter.export_summary(str(output_file))

        assert output_file.exists()

        with open(output_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert data["total"] == 3
        assert data["passed"] == 1
        assert data["failed"] == 2
        assert data["errors"] == 0
        assert data["pass_rate"] == 33.33

    def test_export_summary_with_vuln_and_coverage(self, tmp_path):
        """测试带漏洞和覆盖率的摘要导出"""
        from src.vulnerability_detector import VulnerabilityReport, Vulnerability, VulnerabilityType, Severity

        results = self._create_mock_test_results()

        vuln_report = VulnerabilityReport(total_tests=5)
        vuln_report.add_vulnerability(Vulnerability(
            vuln_type=VulnerabilityType.SQL_INJECTION,
            severity=Severity.HIGH,
            endpoint="/api/test",
            method="POST",
            description="SQL injection detected"
        ))
        vuln_report.add_vulnerability(Vulnerability(
            vuln_type=VulnerabilityType.XSS,
            severity=Severity.MEDIUM,
            endpoint="/api/test2",
            method="GET",
            description="XSS detected"
        ))

        coverage_report = {
            "endpoint_coverage": {"total": 10, "covered": 7, "coverage_rate": 70.0}
        }

        output_file = tmp_path / "summary_full.json"
        exporter = ResultExporter(results, vuln_report, coverage_report)
        exporter.export_summary(str(output_file))

        assert output_file.exists()

        with open(output_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert "vulnerabilities" in data
        assert data["vulnerabilities"]["high"] == 1
        assert data["vulnerabilities"]["medium"] == 1
        assert data["coverage"]["endpoint_coverage"]["total"] == 10

    def test_export_json_empty_results(self, tmp_path):
        """测试空结果导出"""
        output_file = tmp_path / "empty.json"
        exporter = ResultExporter([])
        exporter.export_json(str(output_file))

        assert output_file.exists()

        with open(output_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert data["test_results"] == []
        assert data["summary"]["total"] == 0
        assert data["summary"]["pass_rate"] == 0.0

    def test_export_convenience_functions(self, tmp_path):
        """测试便捷函数"""
        results = self._create_mock_test_results()

        # Test export_json
        json_file = tmp_path / "convenience.json"
        export_json(results, str(json_file), None, None)
        assert json_file.exists()

        # Test export_csv
        csv_file = tmp_path / "convenience.csv"
        export_csv(results, str(csv_file))
        assert csv_file.exists()

        # Test export_summary
        summary_file = tmp_path / "convenience_summary.json"
        export_summary(results, str(summary_file), None, None)
        assert summary_file.exists()

    def test_result_status_handling(self, tmp_path):
        """测试不同状态的结果导出"""
        results = []
        for status in [TestResultStatus.PASS, TestResultStatus.FAIL, TestResultStatus.ERROR, TestResultStatus.SKIP]:
            result = TestResult(
                test_name=f"test_{status.value}",
                endpoint="/api/test",
                method="GET",
                status=status,
                response_status_code=200,
                timestamp="2024-01-01 10:00:00"
            )
            results.append(result)

        output_file = tmp_path / "status_test.json"
        exporter = ResultExporter(results)
        exporter.export_json(str(output_file))

        with open(output_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert len(data["test_results"]) == 4
        statuses = [r["status"] for r in data["test_results"]]
        assert "pass" in statuses
        assert "fail" in statuses
        assert "error" in statuses
        assert "skip" in statuses

    def test_none_response_body(self, tmp_path):
        """测试 None 响应体处理"""
        result = TestResult(
            test_name="test_none_body",
            endpoint="/api/test",
            method="GET",
            status=TestResultStatus.ERROR,
            response_status_code=None,
            response_body=None,
            duration_ms=100.0,
            error_message="Connection refused",
            timestamp="2024-01-01 10:00:00"
        )

        output_file = tmp_path / "none_body.json"
        exporter = ResultExporter([result])
        exporter.export_json(str(output_file))

        with open(output_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert data["test_results"][0]["response_body"] is None
        assert data["test_results"][0]["response_status_code"] is None