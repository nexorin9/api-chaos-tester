"""
CLI 报告生成器单元测试
"""

import pytest
from unittest.mock import Mock, patch
from io import StringIO

from src.cli_reporter import CLIReporter, TestReportSummary
from src.vulnerability_detector import Vulnerability, VulnerabilityReport, VulnerabilityType, Severity


class TestCLIReporter:
    """CLIReporter 单元测试"""

    def setup_method(self):
        """测试前准备"""
        self.reporter = CLIReporter()

    def test_print_header(self):
        """测试打印报告头部"""
        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_header("Test Report")
            mock_print.assert_called_once()

    def test_print_test_summary(self):
        """测试打印测试摘要"""
        summary = TestReportSummary(
            total_tests=10,
            passed_tests=7,
            failed_tests=3,
            vulnerability_count=2,
            duration=1.5
        )
        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_test_summary(summary)
            assert mock_print.call_count > 0

    def test_print_test_summary_all_passed(self):
        """测试全部通过的摘要"""
        summary = TestReportSummary(
            total_tests=10,
            passed_tests=10,
            failed_tests=0,
            vulnerability_count=0,
            duration=2.0
        )
        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_test_summary(summary)
            assert mock_print.call_count > 0

    def test_print_test_summary_all_failed(self):
        """测试全部失败的摘要"""
        summary = TestReportSummary(
            total_tests=10,
            passed_tests=0,
            failed_tests=10,
            vulnerability_count=5,
            duration=3.0
        )
        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_test_summary(summary)
            assert mock_print.call_count > 0

    def test_print_vulnerability_list_empty(self):
        """测试空漏洞列表"""
        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_vulnerability_list([])
            # 应该打印"未发现漏洞"消息
            assert mock_print.call_count >= 1

    def test_print_vulnerability_list_high_severity(self):
        """测试高危漏洞列表"""
        vulns = [
            Vulnerability(
                vuln_type=VulnerabilityType.SQL_INJECTION,
                severity=Severity.HIGH,
                endpoint="/api/test",
                method="POST",
                parameter="username",
                description="SQL注入漏洞",
                evidence="' OR '1'='1"
            )
        ]
        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_vulnerability_list(vulns)
            assert mock_print.call_count > 0

    def test_print_vulnerability_list_medium_severity(self):
        """测试中危漏洞列表"""
        vulns = [
            Vulnerability(
                vuln_type=VulnerabilityType.XSS,
                severity=Severity.MEDIUM,
                endpoint="/api/test",
                method="POST",
                parameter="content",
                description="XSS漏洞",
                evidence="<script>alert(1)</script>"
            )
        ]
        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_vulnerability_list(vulns)
            assert mock_print.call_count > 0

    def test_print_vulnerability_list_low_severity(self):
        """测试低危漏洞列表"""
        vulns = [
            Vulnerability(
                vuln_type=VulnerabilityType.FORMAT_VALIDATION,
                severity=Severity.LOW,
                endpoint="/api/test",
                method="POST",
                parameter="email",
                description="邮箱格式错误",
                evidence="invalid-email"
            )
        ]
        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_vulnerability_list(vulns)
            assert mock_print.call_count > 0

    def test_print_vulnerability_list_mixed_severity(self):
        """测试混合严重性漏洞列表"""
        vulns = [
            Vulnerability(
                vuln_type=VulnerabilityType.SQL_INJECTION,
                severity=Severity.HIGH,
                endpoint="/api/test1",
                method="POST",
                parameter="username",
                description="SQL注入漏洞",
                evidence="' OR '1'='1"
            ),
            Vulnerability(
                vuln_type=VulnerabilityType.XSS,
                severity=Severity.MEDIUM,
                endpoint="/api/test2",
                method="POST",
                parameter="content",
                description="XSS漏洞",
                evidence="<script>alert(1)</script>"
            ),
            Vulnerability(
                vuln_type=VulnerabilityType.FORMAT_VALIDATION,
                severity=Severity.LOW,
                endpoint="/api/test3",
                method="POST",
                parameter="email",
                description="格式错误",
                evidence="invalid"
            )
        ]
        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_vulnerability_list(vulns)
            assert mock_print.call_count > 0

    def test_print_coverage_report(self):
        """测试打印覆盖率报告"""
        coverage_report = {
            "endpoint_coverage": {
                "total": 10,
                "covered": 8,
                "coverage_rate": 80.0,
                "uncovered": []
            },
            "parameter_coverage": {
                "total": 20,
                "covered": 15,
                "coverage_rate": 75.0,
                "uncovered": []
            },
            "rule_coverage": {
                "total": 30,
                "covered": 20,
                "coverage_rate": 66.67,
                "uncovered": []
            },
            "overall_coverage_rate": 74.67
        }
        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_coverage_report(coverage_report)
            assert mock_print.call_count > 0

    def test_print_coverage_report_empty(self):
        """测试打印空覆盖率报告"""
        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_coverage_report({})
            assert mock_print.call_count >= 1

    def test_print_coverage_report_with_gaps(self):
        """测试打印带缺口的覆盖率报告"""
        coverage_report = {
            "endpoint_coverage": {
                "total": 5,
                "covered": 3,
                "coverage_rate": 60.0,
                "uncovered": ["POST /api/test1", "GET /api/test2"]
            },
            "parameter_coverage": {
                "total": 10,
                "covered": 8,
                "coverage_rate": 80.0,
                "uncovered": ["/api/test1/param1"]
            },
            "rule_coverage": {
                "total": 15,
                "covered": 10,
                "coverage_rate": 66.67,
                "uncovered": []
            },
            "overall_coverage_rate": 68.67
        }
        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_coverage_report(coverage_report)
            assert mock_print.call_count > 0

    def test_print_full_report(self):
        """测试打印完整报告"""
        test_results = [
            {"passed": True, "endpoint": "/api/test", "method": "POST", "parameter": "username"},
            {"passed": False, "endpoint": "/api/test", "method": "POST", "parameter": "password", "error": "Invalid"},
        ]
        vulnerabilities = [
            Vulnerability(
                vuln_type=VulnerabilityType.SQL_INJECTION,
                severity=Severity.HIGH,
                endpoint="/api/test",
                method="POST",
                parameter="username",
                description="SQL注入漏洞",
                evidence="' OR '1'='1"
            )
        ]
        coverage_report = {
            "endpoint_coverage": {"total": 1, "covered": 1, "coverage_rate": 100.0, "uncovered": []},
            "parameter_coverage": {"total": 2, "covered": 2, "coverage_rate": 100.0, "uncovered": []},
            "rule_coverage": {"total": 2, "covered": 1, "coverage_rate": 50.0, "uncovered": []},
            "overall_coverage_rate": 83.33
        }

        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_full_report(test_results, vulnerabilities, coverage_report)
            assert mock_print.call_count > 0

    def test_print_full_report_no_summary(self):
        """测试打印完整报告（无摘要）"""
        test_results = [
            {"passed": True, "endpoint": "/api/test", "method": "POST", "parameter": "username"},
            {"passed": True, "endpoint": "/api/test", "method": "POST", "parameter": "password"},
        ]
        vulnerabilities = []

        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_full_report(test_results, vulnerabilities)
            assert mock_print.call_count > 0

    def test_print_vulnerability_table(self):
        """测试打印漏洞汇总表格"""
        vulns = [
            Vulnerability(
                vuln_type=VulnerabilityType.SQL_INJECTION,
                severity=Severity.HIGH,
                endpoint="/api/test",
                method="POST",
                parameter="username",
                description="SQL注入漏洞",
                evidence="' OR '1'='1"
            ),
            Vulnerability(
                vuln_type=VulnerabilityType.XSS,
                severity=Severity.MEDIUM,
                endpoint="/api/test",
                method="POST",
                parameter="content",
                description="XSS漏洞",
                evidence="<script>alert(1)</script>"
            )
        ]

        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_vulnerability_table(vulns)
            assert mock_print.call_count > 0

    def test_print_vulnerability_table_empty(self):
        """测试打印空漏洞表格"""
        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_vulnerability_table([])
            assert mock_print.call_count >= 1

    def test_print_test_result_passed(self):
        """测试打印通过的测试结果"""
        result = {
            "passed": True,
            "endpoint": "/api/test",
            "method": "POST",
            "parameter": "username",
            "test_value": "admin"
        }
        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_test_result(result)
            assert mock_print.call_count >= 1

    def test_print_test_result_failed(self):
        """测试打印失败的测试结果"""
        result = {
            "passed": False,
            "endpoint": "/api/test",
            "method": "POST",
            "parameter": "username",
            "test_value": "admin",
            "error": "Invalid username"
        }
        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_test_result(result)
            assert mock_print.call_count >= 1

    def test_print_batch_results(self):
        """测试批量打印测试结果"""
        results = [
            {"passed": True, "endpoint": "/api/test1", "method": "POST", "parameter": "p1"},
            {"passed": False, "endpoint": "/api/test2", "method": "GET", "parameter": "p2", "error": "Not found"},
            {"passed": True, "endpoint": "/api/test3", "method": "PUT", "parameter": "p3"},
        ]
        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_batch_results(results)
            assert mock_print.call_count > 0

    def test_print_batch_results_with_limit(self):
        """测试批量打印测试结果（限制数量）"""
        results = [
            {"passed": True, "endpoint": f"/api/test{i}", "method": "POST", "parameter": f"p{i}"}
            for i in range(100)
        ]
        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_batch_results(results, limit=10)
            assert mock_print.call_count > 0

    def test_print_success_message(self):
        """测试打印成功消息"""
        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_success_message("测试完成")
            assert mock_print.call_count >= 1

    def test_print_error_message(self):
        """测试打印错误消息"""
        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_error_message("Something went wrong")
            assert mock_print.call_count >= 1

    def test_print_info_message(self):
        """测试打印信息消息"""
        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_info_message("这是一条信息")
            assert mock_print.call_count >= 1

    def test_summary_calculation(self):
        """测试摘要计算逻辑"""
        summary = TestReportSummary(
            total_tests=10,
            passed_tests=7,
            failed_tests=3,
            vulnerability_count=2,
            duration=1.5
        )

        assert summary.total_tests == 10
        assert summary.passed_tests == 7
        assert summary.failed_tests == 3
        assert summary.vulnerability_count == 2
        assert summary.duration == 1.5

    def test_multiple_vuln_types(self):
        """测试多种漏洞类型"""
        vulns = [
            Vulnerability(vuln_type=VulnerabilityType.SQL_INJECTION, severity=Severity.HIGH, endpoint="/api/sql", method="POST", parameter="q", description="SQL注入", evidence="' OR 1=1 --"),
            Vulnerability(vuln_type=VulnerabilityType.XSS, severity=Severity.HIGH, endpoint="/api/xss", method="POST", parameter="c", description="XSS", evidence="<img src=x onerror=alert(1)>"),
            Vulnerability(vuln_type=VulnerabilityType.TYPE_VALIDATION, severity=Severity.MEDIUM, endpoint="/api/type", method="POST", parameter="n", description="类型错误", evidence="abc"),
            Vulnerability(vuln_type=VulnerabilityType.FORMAT_VALIDATION, severity=Severity.LOW, endpoint="/api/format", method="POST", parameter="e", description="格式错误", evidence="not-an-email"),
            Vulnerability(vuln_type=VulnerabilityType.REQUIRED_FIELD_VALIDATION, severity=Severity.HIGH, endpoint="/api/required", method="POST", parameter="name", description="必填字段缺失", evidence=""),
            Vulnerability(vuln_type=VulnerabilityType.ERROR_MESSAGE_LEAK, severity=Severity.MEDIUM, endpoint="/api/leak", method="GET", parameter="id", description="错误信息泄露", evidence="stack trace"),
            Vulnerability(vuln_type=VulnerabilityType.UNEXPECTED_STATUS, severity=Severity.HIGH, endpoint="/api/500", method="POST", parameter="data", description="服务器错误", evidence="500 Internal Server Error"),
            Vulnerability(vuln_type=VulnerabilityType.TIMEOUT, severity=Severity.MEDIUM, endpoint="/api/slow", method="GET", parameter="q", description="超时", evidence="timeout"),
        ]

        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_vulnerability_list(vulns)
            assert mock_print.call_count > 0

        with patch.object(self.reporter.console, 'print') as mock_print:
            self.reporter.print_vulnerability_table(vulns)
            assert mock_print.call_count >= 1
