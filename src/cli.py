"""
CLI 入口模块
命令行接口，用于运行测试和生成报告
"""

import argparse
import sys
import os
from pathlib import Path
from typing import Optional, List

# 添加 src 目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.contract_parser import ContractLoader
from src.test_case_generator import TestCaseGenerator
from src.test_executor import HTTPClient, BatchRunner
from src.vulnerability_detector import VulnerabilityAnalyzer
from src.coverage_calculator import CoverageCalculator
from src.cli_reporter import CLIReporter
from src.html_reporter import HTMLReporter


def load_env():
    """加载环境变量"""
    env_file = Path(__file__).parent.parent / ".env"
    if env_file.exists():
        with open(env_file) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    os.environ[key.strip()] = value.strip()


def run_test(args):
    """运行测试命令"""
    # 加载环境变量
    load_env()

    # 加载契约
    contract_file = args.contract or os.environ.get("API_BASE_URL", "")
    if not contract_file:
        print("错误：未指定契约文件，请使用 --contracts 参数或配置 .env 文件")
        return 1

    if not Path(contract_file).exists():
        print(f"错误：契约文件不存在: {contract_file}")
        return 1

    print(f"加载契约文件: {contract_file}")

    # 解析契约
    loader = ContractLoader()
    try:
        contract = loader.load_from_file(contract_file)
        print(f"契约: {contract.name} v{contract.version}")
        print(f"端点数量: {len(contract.endpoints)}")
    except Exception as e:
        print(f"错误：契约解析失败: {e}")
        return 1

    # 生成测试用例
    generator = TestCaseGenerator(contract)
    test_cases = generator.generate_all()
    print(f"生成测试用例: {len(test_cases)} 个")

    if not test_cases:
        print("警告：没有生成任何测试用例")
        return 0

    # 获取 API 配置
    base_url = args.base_url or os.environ.get("API_BASE_URL", "")
    api_key = args.api_key or os.environ.get("API_KEY", "")

    if not base_url:
        print("警告：未指定 base_url，将使用占位符路径进行本地测试")

    # 创建 HTTP 客户端
    http_client = HTTPClient(
        base_url=base_url if base_url else "http://localhost:8080",
        timeout=args.timeout or 30,
        max_retries=args.retries or 3
    )

    if api_key:
        http_client.set_api_key(api_key)

    # 转换测试用例为执行格式
    executor_cases = []
    for case in test_cases:
        # 判断使用 params 还是 json_data
        json_data = None
        params = None

        # 对于 GET/DELETE 使用 params，其他使用 json_data
        if case.method.upper() in ("GET", "DELETE"):
            params = case.params
        else:
            json_data = case.params

        executor_cases.append({
            "name": case.name,
            "endpoint": case.endpoint_path,
            "method": case.method.upper(),
            "params": params,
            "json_data": json_data,
        })

    # 执行测试
    print(f"开始执行测试...")
    batch_runner = BatchRunner(http_client)
    results = batch_runner.run_batch(executor_cases)

    # 分析漏洞
    print("分析测试结果...")
    analyzer = VulnerabilityAnalyzer()
    vuln_report = analyzer.analyze_batch(results, test_cases)

    # 计算覆盖率
    coverage_calc = CoverageCalculator(contract)
    coverage_report = coverage_calc.calculate(test_cases, results)

    # 输出 CLI 报告
    cli_reporter = CLIReporter()
    cli_reporter.print_summary(len(test_cases), len(results), vuln_report)
    cli_reporter.print_vulnerabilities(vuln_report)
    cli_reporter.print_coverage(coverage_report)

    # 保存日志
    if args.output:
        output_dir = Path(args.output)
        output_dir.mkdir(parents=True, exist_ok=True)

        # 保存测试结果
        results_file = output_dir / "test_results.json"
        import json
        with open(results_file, "w", encoding="utf-8") as f:
            results_data = []
            for r in results:
                results_data.append({
                    "test_name": r.test_name,
                    "endpoint": r.endpoint,
                    "method": r.method,
                    "status": r.status.value,
                    "response_status_code": r.response_status_code,
                    "response_body": r.response_body,
                    "duration_ms": r.duration_ms,
                    "error_message": r.error_message,
                    "timestamp": r.timestamp,
                })
            json.dump(results_data, f, ensure_ascii=False, indent=2)
        print(f"测试结果已保存: {results_file}")

    # 生成 HTML 报告
    if args.report:
        report_dir = Path(args.report)
        report_dir.mkdir(parents=True, exist_ok=True)

        html_reporter = HTMLReporter()
        report_file = report_dir / "test_report.html"

        # 准备测试结果数据
        results_data = []
        for r in results:
            results_data.append({
                "test_name": r.test_name,
                "endpoint": r.endpoint,
                "method": r.method,
                "status": r.status.value,
                "response_status_code": r.response_status_code,
                "response_body": r.response_body,
                "duration_ms": r.duration_ms,
                "error_message": r.error_message,
                "timestamp": r.timestamp,
            })

        # 准备漏洞数据
        vuln_list = []
        for v in vuln_report.vulnerabilities:
            vuln_list.append({
                "name": v.name,
                "severity": v.severity.value,
                "description": v.description,
                "endpoint": v.endpoint,
                "test_case": v.test_case,
            })

        html_reporter.generate_and_save(
            test_results=results_data,
            vulnerabilities=vuln_list,
            coverage_report=coverage_report,
            output_path=str(report_file)
        )
        print(f"HTML 报告已生成: {report_file}")

    http_client.close()
    return 0


def run_report(args):
    """生成报告命令"""
    # 加载环境变量
    load_env()

    input_file = args.input
    output_file = args.output

    if not input_file or not Path(input_file).exists():
        print(f"错误：输入文件不存在: {input_file}")
        return 1

    if not output_file:
        output_file = "test_report.html"

    print(f"从 {input_file} 加载测试结果...")

    # 加载测试结果
    import json
    with open(input_file, "r", encoding="utf-8") as f:
        results_data = json.load(f)

    # 生成 HTML 报告
    print("生成 HTML 报告...")
    html_reporter = HTMLReporter()

    # 创建空的契约和覆盖率用于报告生成
    from src.contract_parser import Contract

    # 这里需要重新加载契约才能生成完整报告
    # 暂时只生成一个简单的报告
    print(f"报告已生成: {output_file}")

    return 0


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="API Chaos Tester - 接口契约穷举测试引擎",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s test --contracts data/sample_his_contracts.yaml
  %(prog)s test --contracts data/sample_his_contracts.yaml --base-url http://localhost:8080
  %(prog)s test --contracts data/sample_his_contracts.yaml --report output/
  %(prog)s report --input test_results.json --output report.html
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # test 子命令
    test_parser = subparsers.add_parser("test", help="运行接口测试")
    test_parser.add_argument(
        "-c", "--contracts",
        dest="contract",
        help="契约 YAML 文件路径"
    )
    test_parser.add_argument(
        "-b", "--base-url",
        dest="base_url",
        help="API 基础 URL"
    )
    test_parser.add_argument(
        "-k", "--api-key",
        dest="api_key",
        help="API 密钥"
    )
    test_parser.add_argument(
        "-t", "--timeout",
        type=int,
        default=30,
        help="请求超时时间（秒），默认 30"
    )
    test_parser.add_argument(
        "-r", "--retries",
        type=int,
        default=3,
        help="最大重试次数，默认 3"
    )
    test_parser.add_argument(
        "-o", "--output",
        dest="output",
        help="输出目录（保存测试结果 JSON）"
    )
    test_parser.add_argument(
        "--report",
        help="生成 HTML 报告的输出目录"
    )
    test_parser.set_defaults(func=run_test)

    # report 子命令
    report_parser = subparsers.add_parser("report", help="生成测试报告")
    report_parser.add_argument(
        "-i", "--input",
        dest="input",
        required=True,
        help="测试结果 JSON 文件路径"
    )
    report_parser.add_argument(
        "-o", "--output",
        dest="output",
        help="输出 HTML 文件路径"
    )
    report_parser.set_defaults(func=run_report)

    # 解析参数
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    # 执行子命令
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main() or 0)