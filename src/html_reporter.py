"""
HTML 报告生成器模块
用 Jinja2 模板生成 HTML 报告，展示测试结果、漏洞详情、覆盖率图表
"""

import os
from typing import Dict, List, Any, Optional
from datetime import datetime
from jinja2 import Environment, FileSystemLoader, select_autoescape

from .vulnerability_detector import Vulnerability, VulnerabilityReport
from .coverage_calculator import CoverageCalculator


class HTMLReporter:
    """HTML 报告生成器"""

    def __init__(self, template_dir: str = None):
        """
        初始化 HTML 报告生成器

        Args:
            template_dir: 模板目录路径，默认为 templates/
        """
        if template_dir is None:
            # 默认使用项目根目录下的 templates
            template_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'templates')

        self.template_dir = template_dir

        # 设置 Jinja2 环境
        self.env = Environment(
            loader=FileSystemLoader(template_dir),
            autoescape=select_autoescape(['html', 'xml']),
            trim_blocks=True,
            lstrip_blocks=True
        )

        # 注册自定义过滤器
        self.env.filters['upper'] = lambda x: x.upper() if x else ''

    def render_report(
        self,
        test_results: List[Dict[str, Any]],
        vulnerabilities: List[Vulnerability],
        coverage_report: Optional[Dict[str, Any]] = None,
        summary: Optional[Dict[str, Any]] = None,
        endpoint_details: Optional[List[Dict[str, Any]]] = None
    ) -> str:
        """
        渲染 HTML 报告

        Args:
            test_results: 测试结果列表
            vulnerabilities: 漏洞列表
            coverage_report: 覆盖率报告
            summary: 测试摘要
            endpoint_details: 端点详情列表

        Returns:
            HTML 报告字符串
        """
        # 加载模板
        template = self.env.get_template('report.html.j2')

        # 准备数据
        if summary is None:
            total = len(test_results)
            passed = sum(1 for r in test_results if r.get('passed', False))
            summary = {
                'total_tests': total,
                'passed_tests': passed,
                'failed_tests': total - passed,
                'vulnerability_count': len(vulnerabilities),
                'duration': 0.0
            }

        # 转换漏洞为字典格式
        vuln_dicts = []
        for v in vulnerabilities:
            if hasattr(v, 'to_dict'):
                vuln_dicts.append(v.to_dict())
            else:
                vuln_dicts.append({
                    'type': v.vuln_type.value if hasattr(v, 'vuln_type') else str(v.vuln_type),
                    'severity': v.severity.value if hasattr(v, 'severity') else str(v.severity),
                    'endpoint': v.endpoint,
                    'method': v.method,
                    'parameter': v.parameter,
                    'description': v.description,
                    'evidence': v.evidence,
                    'suggestion': v.suggestion
                })

        # 准备覆盖率数据
        coverage_data = None
        if coverage_report:
            coverage_data = {
                'endpoint_coverage': coverage_report.get('endpoint_coverage', {}),
                'parameter_coverage': coverage_report.get('parameter_coverage', {}),
                'rule_coverage': coverage_report.get('rule_coverage', {}),
                'overall_coverage_rate': coverage_report.get('overall_coverage_rate', 0)
            }

        # 渲染
        html = template.render(
            summary=summary,
            vulnerabilities=vuln_dicts,
            coverage=coverage_data,
            endpoints=endpoint_details or [],
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        )

        return html

    def save_report(
        self,
        html: str,
        output_path: str
    ) -> None:
        """
        保存 HTML 报告到文件

        Args:
            html: HTML 内容
            output_path: 输出文件路径
        """
        # 确保输出目录存在
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)

    def generate_and_save(
        self,
        test_results: List[Dict[str, Any]],
        vulnerabilities: List[Vulnerability],
        coverage_report: Optional[Dict[str, Any]] = None,
        summary: Optional[Dict[str, Any]] = None,
        output_path: str = 'report.html'
    ) -> str:
        """
        生成并保存 HTML 报告

        Args:
            test_results: 测试结果列表
            vulnerabilities: 漏洞列表
            coverage_report: 覆盖率报告
            summary: 测试摘要
            output_path: 输出文件路径

        Returns:
            输出文件路径
        """
        html = self.render_report(test_results, vulnerabilities, coverage_report, summary)
        self.save_report(html, output_path)
        return output_path


def generate_html_report(
    test_results: List[Dict[str, Any]],
    vulnerabilities: List[Vulnerability],
    coverage_report: Optional[Dict[str, Any]] = None,
    output_path: str = 'report.html'
) -> str:
    """
    便捷函数：生成 HTML 报告

    Args:
        test_results: 测试结果列表
        vulnerabilities: 漏洞列表
        coverage_report: 覆盖率报告
        output_path: 输出文件路径

    Returns:
        输出文件路径
    """
    reporter = HTMLReporter()
    return reporter.generate_and_save(test_results, vulnerabilities, coverage_report, output_path=output_path)