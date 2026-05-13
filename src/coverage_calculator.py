"""
覆盖率计算器模块
统计测试覆盖率：契约覆盖了多少端点、参数、校验规则，输出覆盖率百分比与缺口清单
"""

from typing import Dict, List, Any, Set, Tuple, Optional
from dataclasses import dataclass, field
from collections import defaultdict

from .contract_parser import Contract, Endpoint, Parameter, ValidationRule


@dataclass
class EndpointCoverage:
    """端点覆盖率"""
    total_endpoints: int = 0
    covered_endpoints: int = 0
    uncovered_endpoints: List[str] = field(default_factory=list)

    @property
    def coverage_rate(self) -> float:
        if self.total_endpoints == 0:
            return 0.0
        return self.covered_endpoints / self.total_endpoints * 100

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total": self.total_endpoints,
            "covered": self.covered_endpoints,
            "uncovered": self.uncovered_endpoints,
            "coverage_rate": round(self.coverage_rate, 2)
        }


@dataclass
class ParameterCoverage:
    """参数覆盖率"""
    total_parameters: int = 0
    covered_parameters: int = 0
    uncovered_parameters: List[Tuple[str, str]] = field(default_factory=list)
    # (endpoint_path, parameter_name)

    @property
    def coverage_rate(self) -> float:
        if self.total_parameters == 0:
            return 0.0
        return self.covered_parameters / self.total_parameters * 100

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total": self.total_parameters,
            "covered": self.covered_parameters,
            "uncovered": [f"{ep}/{param}" for ep, param in self.uncovered_parameters],
            "coverage_rate": round(self.coverage_rate, 2)
        }


@dataclass
class RuleCoverage:
    """校验规则覆盖率"""
    total_rules: int = 0
    covered_rules: int = 0
    uncovered_rules: List[Tuple[str, str, str]] = field(default_factory=list)
    # (endpoint_path, parameter_name, rule_type)

    @property
    def coverage_rate(self) -> float:
        if self.total_rules == 0:
            return 0.0
        return self.covered_rules / self.total_rules * 100

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total": self.total_rules,
            "covered": self.covered_rules,
            "uncovered": [f"{ep}/{param}/{rule}" for ep, param, rule in self.uncovered_rules],
            "coverage_rate": round(self.coverage_rate, 2)
        }


class CoverageCalculator:
    """覆盖率计算器"""

    def __init__(self, contract: Contract):
        self.contract = contract
        self.endpoint_coverage: Optional[EndpointCoverage] = None
        self.parameter_coverage: Optional[ParameterCoverage] = None
        self.rule_coverage: Optional[RuleCoverage] = None

    def calculate_endpoint_coverage(
        self,
        tested_endpoints: List[Tuple[str, str]] = None
    ) -> EndpointCoverage:
        """
        计算端点覆盖率

        Args:
            tested_endpoints: 已测试的 (path, method) 列表
        """
        tested = tested_endpoints or []
        tested_set = set((ep.upper(), m.upper()) for ep, m in tested)

        all_endpoints = [(ep.path, ep.method) for ep in self.contract.endpoints]
        total = len(all_endpoints)

        covered = 0
        uncovered = []

        for path, method in all_endpoints:
            if (path.upper(), method.upper()) in tested_set:
                covered += 1
            else:
                uncovered.append(f"{method.upper()} {path}")

        self.endpoint_coverage = EndpointCoverage(
            total_endpoints=total,
            covered_endpoints=covered,
            uncovered_endpoints=uncovered
        )
        return self.endpoint_coverage

    def calculate_parameter_coverage(
        self,
        tested_parameters: List[Tuple[str, str, str]] = None
    ) -> ParameterCoverage:
        """
        计算参数覆盖率

        Args:
            tested_parameters: 已测试的 (endpoint_path, method, param_name) 列表
        """
        tested = tested_parameters or []
        tested_set = set((ep, param) for ep, _, param in tested)

        all_params: List[Tuple[str, str]] = []
        for ep in self.contract.endpoints:
            for param in ep.parameters:
                all_params.append((ep.path, param.name))

        total = len(all_params)

        covered = 0
        uncovered = []

        for path, param_name in all_params:
            if (path, param_name) in tested_set:
                covered += 1
            else:
                uncovered.append((path, param_name))

        self.parameter_coverage = ParameterCoverage(
            total_parameters=total,
            covered_parameters=covered,
            uncovered_parameters=uncovered
        )
        return self.parameter_coverage

    def calculate_rule_coverage(
        self,
        tested_rules: List[Tuple[str, str, str, str]] = None
    ) -> RuleCoverage:
        """
        计算校验规则覆盖率

        Args:
            tested_rules: 已测试的 (endpoint_path, method, param_name, rule_type) 列表
            rule_type: min_length, max_length, pattern, enum, minimum, maximum
        """
        tested = tested_rules or []
        tested_set = set((ep, param, rule) for ep, _, param, rule in tested)

        all_rules: List[Tuple[str, str, str]] = []
        for ep in self.contract.endpoints:
            for param in ep.parameters:
                rule = param.validation
                if rule.min_length is not None:
                    all_rules.append((ep.path, param.name, "min_length"))
                if rule.max_length is not None:
                    all_rules.append((ep.path, param.name, "max_length"))
                if rule.pattern is not None:
                    all_rules.append((ep.path, param.name, "pattern"))
                if rule.enum is not None:
                    all_rules.append((ep.path, param.name, "enum"))
                if rule.minimum is not None:
                    all_rules.append((ep.path, param.name, "minimum"))
                if rule.maximum is not None:
                    all_rules.append((ep.path, param.name, "maximum"))

        total = len(all_rules)

        covered = 0
        uncovered = []

        for path, param_name, rule_type in all_rules:
            if (path, param_name, rule_type) in tested_set:
                covered += 1
            else:
                uncovered.append((path, param_name, rule_type))

        self.rule_coverage = RuleCoverage(
            total_rules=total,
            covered_rules=covered,
            uncovered_rules=uncovered
        )
        return self.rule_coverage

    def calculate_all(
        self,
        tested_endpoints: List[Tuple[str, str]] = None,
        tested_parameters: List[Tuple[str, str, str]] = None,
        tested_rules: List[Tuple[str, str, str, str]] = None
    ) -> Dict[str, Any]:
        """
        计算所有覆盖率

        Returns:
            包含端点、参数、规则覆盖率以及综合覆盖率的字典
        """
        endpoint_cov = self.calculate_endpoint_coverage(tested_endpoints)
        param_cov = self.calculate_parameter_coverage(tested_parameters)
        rule_cov = self.calculate_rule_coverage(tested_rules)

        # 综合覆盖率（加权平均，端点占40%，参数占30%，规则占30%）
        overall = (
            endpoint_cov.coverage_rate * 0.4 +
            param_cov.coverage_rate * 0.3 +
            rule_cov.coverage_rate * 0.3
        )

        return {
            "endpoint_coverage": endpoint_cov.to_dict(),
            "parameter_coverage": param_cov.to_dict(),
            "rule_coverage": rule_cov.to_dict(),
            "overall_coverage_rate": round(overall, 2)
        }

    def get_coverage_gaps(self) -> List[str]:
        """
        获取覆盖率缺口清单

        Returns:
            缺口描述列表
        """
        gaps = []

        if self.endpoint_coverage and self.endpoint_coverage.uncovered_endpoints:
            gaps.append(f"【端点缺口】未测试端点 {len(self.endpoint_coverage.uncovered_endpoints)} 个:")
            for ep in self.endpoint_coverage.uncovered_endpoints:
                gaps.append(f"  - {ep}")

        if self.parameter_coverage and self.parameter_coverage.uncovered_parameters:
            gaps.append(f"【参数缺口】未测试参数 {len(self.parameter_coverage.uncovered_parameters)} 个:")
            for ep, param in self.parameter_coverage.uncovered_parameters:
                gaps.append(f"  - {ep}/{param}")

        if self.rule_coverage and self.rule_coverage.uncovered_rules:
            gaps.append(f"【规则缺口】未测试校验规则 {len(self.rule_coverage.uncovered_rules)} 个:")
            for ep, param, rule in self.rule_coverage.uncovered_rules:
                gaps.append(f"  - {ep}/{param}/{rule}")

        return gaps

    def generate_coverage_report(self) -> str:
        """
        生成覆盖率报告文本

        Returns:
            格式化的覆盖率报告
        """
        if not all([self.endpoint_coverage, self.parameter_coverage, self.rule_coverage]):
            return "请先调用 calculate_all() 方法计算覆盖率"

        lines = []
        lines.append("=" * 60)
        lines.append("覆盖率报告")
        lines.append("=" * 60)
        lines.append(f"端点覆盖率: {self.endpoint_coverage.coverage_rate:.2f}% "
                    f"({self.endpoint_coverage.covered_endpoints}/{self.endpoint_coverage.total_endpoints})")
        lines.append(f"参数覆盖率: {self.parameter_coverage.coverage_rate:.2f}% "
                    f"({self.parameter_coverage.covered_parameters}/{self.parameter_coverage.total_parameters})")
        lines.append(f"规则覆盖率: {self.rule_coverage.coverage_rate:.2f}% "
                    f"({self.rule_coverage.covered_rules}/{self.rule_coverage.total_rules})")

        # 计算综合覆盖率
        overall = (
            self.endpoint_coverage.coverage_rate * 0.4 +
            self.parameter_coverage.coverage_rate * 0.3 +
            self.rule_coverage.coverage_rate * 0.3
        )
        lines.append(f"综合覆盖率: {overall:.2f}%")
        lines.append("=" * 60)

        gaps = self.get_coverage_gaps()
        if gaps:
            lines.append("\n覆盖率缺口:")
            lines.extend(gaps)

        return "\n".join(lines)


class CoverageBuilder:
    """用于从测试执行记录构建覆盖率数据的辅助类"""

    def __init__(self, contract: Contract):
        self.contract = contract
        self.tested_endpoints: Set[Tuple[str, str]] = set()
        self.tested_parameters: Set[Tuple[str, str]] = set()
        self.tested_rules: Set[Tuple[str, str, str]] = set()

    def add_tested_endpoint(self, path: str, method: str):
        """记录已测试的端点"""
        self.tested_endpoints.add((path, method.upper()))

    def add_tested_parameter(self, path: str, param_name: str):
        """记录已测试的参数"""
        self.tested_parameters.add((path, param_name))

    def add_tested_rule(self, path: str, param_name: str, rule_type: str):
        """记录已测试的规则"""
        self.tested_rules.add((path, param_name, rule_type))

    def build(self) -> Dict[str, Any]:
        """
        构建覆盖率数据

        Returns:
            覆盖率字典
        """
        tested_endpoints = list(self.tested_endpoints)
        tested_parameters = [(ep, "", param) for ep, param in self.tested_parameters]
        tested_rules = [(ep, "", param, rule) for ep, param, rule in self.tested_rules]

        calculator = CoverageCalculator(self.contract)
        return calculator.calculate_all(tested_endpoints, tested_parameters, tested_rules)