"""
CLI 报告生成器模块
用 rich 库生成 CLI 彩色报告，展示测试摘要、漏洞列表、覆盖率
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.progress import Progress, SpinnerColumn, TextColumn

from .vulnerability_detector import Vulnerability, VulnerabilityReport, VulnerabilityAnalyzer, VulnerabilityType
from .coverage_calculator import CoverageCalculator


@dataclass
class TestReportSummary:
    """测试摘要"""
    total_tests: int = 0
    passed_tests: int = 0
    failed_tests: int = 0
    vulnerability_count: int = 0
    duration: float = 0.0


class CLIReporter:
    """CLI 彩色报告生成器"""

    def __init__(self):
        self.console = Console()
        self.analyzer = VulnerabilityAnalyzer()

    def print_header(self, title: str):
        """打印报告头部"""
        panel = Panel(
            f"[bold cyan]{title}[/bold cyan]",
            border_style="cyan",
            expand=False
        )
        self.console.print(panel)

    def print_test_summary(self, summary: TestReportSummary):
        """打印测试摘要"""
        self.console.print()
        self.console.print("[bold]测试摘要[/bold]")
        self.console.print("-" * 40)

        # 统计数据
        passed_rate = (summary.passed_tests / summary.total_tests * 100) if summary.total_tests > 0 else 0
        failed_rate = (summary.failed_tests / summary.total_tests * 100) if summary.total_tests > 0 else 0

        stats = [
            f"总测试数: [green]{summary.total_tests}[/green]",
            f"通过: [green]{summary.passed_tests}[/green] ({passed_rate:.1f}%)",
            f"失败: [red]{summary.failed_tests}[/red] ({failed_rate:.1f}%)",
            f"发现漏洞: [yellow]{summary.vulnerability_count}[/yellow]",
            f"耗时: {summary.duration:.2f}s",
        ]

        for stat in stats:
            self.console.print(f"  {stat}")

        self.console.print()

    def print_vulnerability_list(self, vulnerabilities: List[Vulnerability]):
        """打印漏洞列表，按严重性分组"""
        if not vulnerabilities:
            self.console.print("[green]未发现漏洞 ✓[/green]")
            self.console.print()
            return

        # 按严重性分组
        severity_groups: Dict[str, List[Vulnerability]] = {
            "high": [],
            "medium": [],
            "low": []
        }

        for vuln in vulnerabilities:
            severity_groups[vuln.severity.value].append(vuln)

        # 打印各严重性级别
        for severity, vulns in severity_groups.items():
            if not vulns:
                continue

            color_map = {
                "high": "red",
                "medium": "yellow",
                "low": "blue"
            }
            label_map = {
                "high": "高危漏洞",
                "medium": "中危漏洞",
                "low": "低危漏洞"
            }

            severity_label = label_map[severity]
            severity_color = color_map[severity]

            self.console.print(f"[bold][{severity_color}]{severity_label}[/bold] ({len(vulns)} 个)[/bold]")

            for i, vuln in enumerate(vulns, 1):
                # 漏洞类型图标
                type_emoji = {
                    VulnerabilityType.SQL_INJECTION: "💉",
                    VulnerabilityType.XSS: "⚠️",
                    VulnerabilityType.TYPE_VALIDATION: "🔢",
                    VulnerabilityType.FORMAT_VALIDATION: "📅",
                    VulnerabilityType.REQUIRED_FIELD_VALIDATION: "❗",
                    VulnerabilityType.ERROR_MESSAGE_LEAK: "🔓",
                    VulnerabilityType.UNEXPECTED_STATUS: "🚨",
                    VulnerabilityType.TIMEOUT: "⏱️"
                }.get(vuln.vuln_type, "❓")

                vuln_text = Text()
                vuln_text.append(f"{type_emoji} {vuln.vuln_type.value.upper()}")
                vuln_text.append(f" - {vuln.endpoint} {vuln.method}")
                vuln_text.append(f"\n    参数: {vuln.parameter}")
                vuln_text.append(f"\n    描述: {vuln.description}")

                if vuln.evidence:
                    vuln_text.append(f"\n    测试值: [italic]{vuln.evidence}[/italic]")

                severity_val = vuln.severity.value
                if severity_val == "high":
                    vuln_text.stylize("bold red")
                elif severity_val == "medium":
                    vuln_text.stylize("yellow")
                else:
                    vuln_text.stylize("blue")

                self.console.print(f"  {i}. ", end="")
                self.console.print(vuln_text)
                self.console.print()

    def print_coverage_report(self, coverage_report: Dict[str, Any]):
        """打印覆盖率报告"""
        if not coverage_report:
            self.console.print("[dim]覆盖率数据不可用[/dim]")
            return

        self.console.print()
        self.console.print("[bold]测试覆盖率[/bold]")
        self.console.print("-" * 40)

        endpoint_cov = coverage_report.get("endpoint_coverage", {})
        param_cov = coverage_report.get("parameter_coverage", {})
        rule_cov = coverage_report.get("rule_coverage", {})
        overall = coverage_report.get("overall_coverage_rate", 0)

        # 端点覆盖率
        ep_rate = endpoint_cov.get("coverage_rate", 0)
        ep_color = "green" if ep_rate >= 80 else "yellow" if ep_rate >= 50 else "red"
        self.console.print(f"  端点覆盖: [{ep_color}]{ep_rate:.1f}%[/] "
                          f"({endpoint_cov.get('covered', 0)}/{endpoint_cov.get('total', 0)})")

        # 参数覆盖率
        p_rate = param_cov.get("coverage_rate", 0)
        p_color = "green" if p_rate >= 80 else "yellow" if p_rate >= 50 else "red"
        self.console.print(f"  参数覆盖: [{p_color}]{p_rate:.1f}%[/] "
                          f"({param_cov.get('covered', 0)}/{param_cov.get('total', 0)})")

        # 规则覆盖率
        r_rate = rule_cov.get("coverage_rate", 0)
        r_color = "green" if r_rate >= 80 else "yellow" if r_rate >= 50 else "red"
        self.console.print(f"  规则覆盖: [{r_color}]{r_rate:.1f}%[/] "
                          f"({rule_cov.get('covered', 0)}/{rule_cov.get('total', 0)})")

        # 综合覆盖率
        o_color = "green" if overall >= 80 else "yellow" if overall >= 50 else "red"
        self.console.print(f"  [bold]综合覆盖: [bold][{o_color}]{overall:.1f}%[/]")

        self.console.print()

        # 覆盖率缺口
        uncovered = []
        for ep in endpoint_cov.get("uncovered", []):
            uncovered.append(f"端点: {ep}")
        for p in param_cov.get("uncovered", []):
            uncovered.append(f"参数: {p}")
        for r in rule_cov.get("uncovered", []):
            uncovered.append(f"规则: {r}")

        if uncovered:
            self.console.print("[bold]覆盖率缺口清单[/bold]")
            for item in uncovered[:10]:  # 最多显示10个
                self.console.print(f"  - {item}")
            if len(uncovered) > 10:
                self.console.print(f"  ... 还有 {len(uncovered) - 10} 个缺口")
            self.console.print()

    def print_full_report(
        self,
        test_results: List[Dict[str, Any]],
        vulnerabilities: List[Vulnerability],
        coverage_report: Optional[Dict[str, Any]] = None,
        summary: Optional[TestReportSummary] = None
    ):
        """
        打印完整报告

        Args:
            test_results: 测试结果列表
            vulnerabilities: 漏洞列表
            coverage_report: 覆盖率报告
            summary: 测试摘要（可选）
        """
        self.print_header("API Chaos Tester - 测试报告")

        # 如果没有提供摘要，从结果计算
        if summary is None:
            total = len(test_results)
            passed = sum(1 for r in test_results if r.get("passed", False))
            failed = total - passed
            summary = TestReportSummary(
                total_tests=total,
                passed_tests=passed,
                failed_tests=failed,
                vulnerability_count=len(vulnerabilities)
            )

        self.print_test_summary(summary)
        self.print_vulnerability_list(vulnerabilities)

        if coverage_report:
            self.print_coverage_report(coverage_report)

    def print_vulnerability_table(self, vulnerabilities: List[Vulnerability]):
        """打印漏洞汇总表格"""
        if not vulnerabilities:
            self.console.print("[green]未发现漏洞 ✓[/green]")
            return

        table = Table(title="漏洞汇总", show_header=True, header_style="bold magenta")
        table.add_column("序号", style="dim", width=4)
        table.add_column("类型", style="cyan")
        table.add_column("严重性", width=8)
        table.add_column("端点", width=20)
        table.add_column("参数", width=15)
        table.add_column("描述", width=40)

        for i, vuln in enumerate(vulnerabilities, 1):
            severity_val = vuln.severity.value
            severity_style = {
                "high": "bold red",
                "medium": "yellow",
                "low": "blue"
            }.get(severity_val, "")

            table.add_row(
                str(i),
                vuln.vuln_type.value.upper(),
                f"[{severity_style}]{vuln.severity.value.upper()}[/{severity_style}]",
                f"{vuln.method} {vuln.endpoint}",
                vuln.parameter or "-",
                vuln.description
            )

        self.console.print()
        self.console.print(table)
        self.console.print()

    def print_test_result(self, result: Dict[str, Any]):
        """打印单个测试结果"""
        status = result.get("passed", False)
        status_str = "[green]PASS[/green]" if status else "[red]FAIL[/red]"

        endpoint = result.get("endpoint", "unknown")
        method = result.get("method", "unknown")
        parameter = result.get("parameter", "-")
        test_value = result.get("test_value", "")

        self.console.print(f"{status_str} {method} {endpoint} - {parameter}")
        if test_value:
            self.console.print(f"    测试值: {test_value}")

        if not status and result.get("error"):
            self.console.print(f"    [red]错误: {result['error']}[/red]")

    def print_batch_results(self, results: List[Dict[str, Any]], limit: int = 50):
        """批量打印测试结果"""
        self.console.print()
        self.console.print(f"[bold]测试结果详情[/bold] (共 {len(results)} 项，显示前 {min(len(results), limit)} 项)")
        self.console.print("-" * 60)

        for result in results[:limit]:
            self.print_test_result(result)

        if len(results) > limit:
            self.console.print(f"\n... 还有 {len(results) - limit} 项结果")

    def print_success_message(self, message: str = "测试完成"):
        """打印成功消息"""
        self.console.print()
        self.console.print(Panel(
            f"[bold green]{message}[/bold green]",
            border_style="green",
            expand=False
        ))

    def print_error_message(self, message: str):
        """打印错误消息"""
        self.console.print()
        self.console.print(Panel(
            f"[bold red]错误: {message}[/bold red]",
            border_style="red",
            expand=False
        ))

    def print_info_message(self, message: str):
        """打印信息消息"""
        self.console.print(f"[dim]{message}[/dim]")

    def print_loading(self, message: str = "执行中..."):
        """打印加载状态"""
        return Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=self.console,
        )
