"""
HTML Reporter 单元测试
"""

import os
import sys
import tempfile
import shutil
from datetime import datetime

# 确保 src 目录在 path 中
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.html_reporter import HTMLReporter, generate_html_report
from src.vulnerability_detector import Vulnerability, VulnerabilityType, Severity


def create_test_vulnerability():
    """创建测试漏洞"""
    return Vulnerability(
        vuln_type=VulnerabilityType.SQL_INJECTION,
        severity=Severity.HIGH,
        endpoint="/api/patient/query",
        method="POST",
        parameter="name",
        description="疑似 SQL 注入漏洞",
        evidence="sql syntax error at line 1",
        suggestion="使用参数化查询"
    )


def test_html_reporter_init():
    """测试 HTMLReporter 初始化"""
    reporter = HTMLReporter()
    assert reporter is not None
    assert reporter.template_dir is not None
    print("✓ HTMLReporter 初始化成功")


def test_render_report_basic():
    """测试基本报告渲染"""
    reporter = HTMLReporter()

    test_results = [
        {'passed': True, 'endpoint': '/api/test', 'method': 'GET'},
        {'passed': False, 'endpoint': '/api/test2', 'method': 'POST'}
    ]

    vulnerabilities = [create_test_vulnerability()]

    summary = {
        'total_tests': 10,
        'passed_tests': 7,
        'failed_tests': 3,
        'vulnerability_count': 2,
        'duration': 1.5
    }

    html = reporter.render_report(
        test_results=test_results,
        vulnerabilities=vulnerabilities,
        summary=summary
    )

    assert html is not None
    assert len(html) > 0
    assert 'API Chaos Tester' in html
    assert '测试摘要' in html
    assert 'SQL_INJECTION' in html
    print("✓ 基本报告渲染成功")


def test_render_report_with_coverage():
    """测试带覆盖率的报告渲染"""
    reporter = HTMLReporter()

    test_results = [{'passed': True, 'endpoint': '/api/test', 'method': 'GET'}]
    vulnerabilities = [create_test_vulnerability()]

    coverage_report = {
        'endpoint_coverage': {
            'total': 10,
            'covered': 8,
            'uncovered': ['/api/secret1', '/api/secret2'],
            'coverage_rate': 80.0
        },
        'parameter_coverage': {
            'total': 20,
            'covered': 15,
            'uncovered': ['param1', 'param2'],
            'coverage_rate': 75.0
        },
        'rule_coverage': {
            'total': 15,
            'covered': 12,
            'uncovered': ['rule1'],
            'coverage_rate': 80.0
        },
        'overall_coverage_rate': 78.3
    }

    html = reporter.render_report(
        test_results=test_results,
        vulnerabilities=vulnerabilities,
        coverage_report=coverage_report
    )

    assert html is not None
    assert '覆盖率' in html
    assert '78.3' in html
    print("✓ 带覆盖率报告渲染成功")


def test_render_report_empty_vulnerabilities():
    """测试无漏洞的报告渲染"""
    reporter = HTMLReporter()

    test_results = [{'passed': True, 'endpoint': '/api/test', 'method': 'GET'}]
    vulnerabilities = []

    summary = {
        'total_tests': 5,
        'passed_tests': 5,
        'failed_tests': 0,
        'vulnerability_count': 0,
        'duration': 0.5
    }

    html = reporter.render_report(
        test_results=test_results,
        vulnerabilities=vulnerabilities,
        summary=summary
    )

    assert html is not None
    assert '未发现漏洞' in html or '恭喜' in html
    print("✓ 无漏洞报告渲染成功")


def test_save_report():
    """测试报告保存功能"""
    reporter = HTMLReporter()

    test_results = [{'passed': True, 'endpoint': '/api/test', 'method': 'GET'}]
    vulnerabilities = []

    html = reporter.render_report(test_results, vulnerabilities)

    # 创建临时文件
    temp_dir = tempfile.mkdtemp()
    try:
        output_path = os.path.join(temp_dir, 'test_report.html')
        reporter.save_report(html, output_path)

        assert os.path.exists(output_path)

        # 验证文件内容
        with open(output_path, 'r', encoding='utf-8') as f:
            content = f.read()
            assert 'API Chaos Tester' in content
        print("✓ 报告保存成功")
    finally:
        shutil.rmtree(temp_dir)


def test_generate_and_save():
    """测试生成并保存功能"""
    temp_dir = tempfile.mkdtemp()
    try:
        output_path = os.path.join(temp_dir, 'report.html')

        test_results = [
            {'passed': True, 'endpoint': '/api/test1', 'method': 'GET'},
            {'passed': False, 'endpoint': '/api/test2', 'method': 'POST'}
        ]
        vulnerabilities = [create_test_vulnerability()]

        result_path = generate_html_report(
            test_results=test_results,
            vulnerabilities=vulnerabilities,
            output_path=output_path
        )

        assert os.path.exists(result_path)

        with open(result_path, 'r', encoding='utf-8') as f:
            content = f.read()
            assert 'API Chaos Tester' in content
            assert 'SQL_INJECTION' in content
        print("✓ 生成并保存功能正常")
    finally:
        shutil.rmtree(temp_dir)


def test_vulnerability_to_dict_conversion():
    """测试漏洞对象到字典的转换"""
    reporter = HTMLReporter()

    vuln = create_test_vulnerability()
    test_results = [{'passed': True, 'endpoint': '/api/test', 'method': 'GET'}]

    # 测试 render_report 能正确处理 Vulnerability 对象
    html = reporter.render_report(
        test_results=test_results,
        vulnerabilities=[vuln]
    )

    assert 'SQL_INJECTION' in html
    assert 'HIGH' in html
    print("✓ 漏洞对象到字典转换正常")


def test_multiple_vulnerabilities():
    """测试多漏洞报告"""
    reporter = HTMLReporter()

    vulns = [
        Vulnerability(
            vuln_type=VulnerabilityType.SQL_INJECTION,
            severity=Severity.HIGH,
            endpoint="/api/patient/query",
            method="POST",
            parameter="name",
            description="SQL 注入漏洞"
        ),
        Vulnerability(
            vuln_type=VulnerabilityType.XSS,
            severity=Severity.MEDIUM,
            endpoint="/api/patient/search",
            method="GET",
            parameter="query",
            description="XSS 漏洞"
        ),
        Vulnerability(
            vuln_type=VulnerabilityType.FORMAT_VALIDATION,
            severity=Severity.LOW,
            endpoint="/api/patient/create",
            method="POST",
            parameter="phone",
            description="格式校验缺失"
        )
    ]

    test_results = [{'passed': True, 'endpoint': '/api/test', 'method': 'GET'}]

    html = reporter.render_report(
        test_results=test_results,
        vulnerabilities=vulns
    )

    assert 'SQL_INJECTION' in html
    assert 'XSS' in html
    assert 'FORMAT_VALIDATION' in html
    assert '高危' in html or 'HIGH' in html
    print("✓ 多漏洞报告渲染成功")


def test_summary_calculation():
    """测试摘要自动计算"""
    reporter = HTMLReporter()

    # 不提供 summary 时自动计算
    test_results = [
        {'passed': True, 'endpoint': '/api/test1', 'method': 'GET'},
        {'passed': False, 'endpoint': '/api/test2', 'method': 'POST'},
        {'passed': True, 'endpoint': '/api/test3', 'method': 'GET'},
    ]

    html = reporter.render_report(
        test_results=test_results,
        vulnerabilities=[]
    )

    assert html is not None
    # 自动计算应该是 3 个测试，2 通过，1 失败
    assert '3' in html  # total
    print("✓ 摘要自动计算正常")


if __name__ == '__main__':
    print("=" * 60)
    print("HTML Reporter 单元测试")
    print("=" * 60)

    test_html_reporter_init()
    test_render_report_basic()
    test_render_report_with_coverage()
    test_render_report_empty_vulnerabilities()
    test_save_report()
    test_generate_and_save()
    test_vulnerability_to_dict_conversion()
    test_multiple_vulnerabilities()
    test_summary_calculation()

    print("=" * 60)
    print("所有测试通过！")
    print("=" * 60)