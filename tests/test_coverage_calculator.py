"""
覆盖率计算器单元测试
"""

import pytest
from src.coverage_calculator import (
    CoverageCalculator,
    CoverageBuilder,
    EndpointCoverage,
    ParameterCoverage,
    RuleCoverage
)
from src.contract_parser import Contract, Endpoint, Parameter, ValidationRule, ExpectedResponse


def create_sample_contract() -> Contract:
    """创建示例契约用于测试"""
    endpoints = [
        Endpoint(
            path="/api/patients",
            method="GET",
            description="获取患者列表",
            parameters=[
                Parameter(name="page", param_type="integer", required=False, validation=ValidationRule(minimum=1)),
                Parameter(name="size", param_type="integer", required=False, validation=ValidationRule(minimum=1, maximum=100)),
            ],
            expected_response=ExpectedResponse(status_code=200)
        ),
        Endpoint(
            path="/api/patients",
            method="POST",
            description="创建患者",
            parameters=[
                Parameter(name="name", param_type="string", required=True, validation=ValidationRule(min_length=1, max_length=50)),
                Parameter(name="age", param_type="integer", required=True, validation=ValidationRule(minimum=0, maximum=150)),
                Parameter(name="gender", param_type="string", required=True, validation=ValidationRule(enum=["male", "female", "other"])),
            ],
            expected_response=ExpectedResponse(status_code=201)
        ),
        Endpoint(
            path="/api/patients/{id}",
            method="GET",
            description="获取患者详情",
            parameters=[
                Parameter(name="id", param_type="string", required=True, validation=ValidationRule(min_length=1)),
            ],
            expected_response=ExpectedResponse(status_code=200)
        ),
    ]
    return Contract(name="Test Contract", version="1.0", endpoints=endpoints)


class TestEndpointCoverage:
    """端点覆盖率测试"""

    def test_endpoint_coverage_empty(self):
        """未测试任何端点的情况"""
        contract = create_sample_contract()
        calc = CoverageCalculator(contract)
        cov = calc.calculate_endpoint_coverage([])

        assert cov.total_endpoints == 3
        assert cov.covered_endpoints == 0
        assert len(cov.uncovered_endpoints) == 3
        assert cov.coverage_rate == 0.0

    def test_endpoint_coverage_partial(self):
        """部分覆盖端点"""
        contract = create_sample_contract()
        calc = CoverageCalculator(contract)
        cov = calc.calculate_endpoint_coverage([
            ("/api/patients", "GET"),
            ("/api/patients/{id}", "GET"),
        ])

        assert cov.total_endpoints == 3
        assert cov.covered_endpoints == 2
        assert len(cov.uncovered_endpoints) == 1
        assert cov.coverage_rate == pytest.approx(66.67, rel=0.1)

    def test_endpoint_coverage_full(self):
        """完全覆盖端点"""
        contract = create_sample_contract()
        calc = CoverageCalculator(contract)
        cov = calc.calculate_endpoint_coverage([
            ("/api/patients", "GET"),
            ("/api/patients", "POST"),
            ("/api/patients/{id}", "GET"),
        ])

        assert cov.total_endpoints == 3
        assert cov.covered_endpoints == 3
        assert len(cov.uncovered_endpoints) == 0
        assert cov.coverage_rate == 100.0

    def test_endpoint_coverage_to_dict(self):
        """测试端点覆盖率序列化"""
        contract = create_sample_contract()
        calc = CoverageCalculator(contract)
        cov = calc.calculate_endpoint_coverage([("/api/patients", "GET")])

        d = cov.to_dict()
        assert d["total"] == 3
        assert d["covered"] == 1
        assert len(d["uncovered"]) == 2


class TestParameterCoverage:
    """参数覆盖率测试"""

    def test_parameter_coverage_empty(self):
        """未测试任何参数的情况"""
        contract = create_sample_contract()
        calc = CoverageCalculator(contract)
        cov = calc.calculate_parameter_coverage([])

        assert cov.total_parameters == 6  # page, size, name, age, gender, id
        assert cov.covered_parameters == 0
        assert cov.coverage_rate == 0.0

    def test_parameter_coverage_partial(self):
        """部分覆盖参数"""
        contract = create_sample_contract()
        calc = CoverageCalculator(contract)
        # Test: /api/patients GET has page and size
        cov = calc.calculate_parameter_coverage([
            ("/api/patients", "GET", "page"),
            ("/api/patients", "GET", "size"),
        ])

        assert cov.total_parameters == 6
        assert cov.covered_parameters == 2

    def test_parameter_coverage_to_dict(self):
        """测试参数覆盖率序列化"""
        contract = create_sample_contract()
        calc = CoverageCalculator(contract)
        cov = calc.calculate_parameter_coverage([("/api/patients", "GET", "page")])

        d = cov.to_dict()
        assert d["total"] == 6
        assert d["covered"] == 1


class TestRuleCoverage:
    """校验规则覆盖率测试"""

    def test_rule_coverage_empty(self):
        """未测试任何规则的情况"""
        contract = create_sample_contract()
        calc = CoverageCalculator(contract)
        cov = calc.calculate_rule_coverage([])

        # /api/patients GET: page has minimum, size has minimum and maximum
        # /api/patients POST: name has min_length and max_length, age has minimum and maximum, gender has enum
        # /api/patients/{id} GET: id has min_length
        # Total rules: 1 + 2 + 2 + 2 + 1 = 8... actually it's 9 (size has 2 rules: minimum and maximum)
        assert cov.total_rules == 9
        assert cov.covered_rules == 0

    def test_rule_coverage_partial(self):
        """部分覆盖规则"""
        contract = create_sample_contract()
        calc = CoverageCalculator(contract)
        cov = calc.calculate_rule_coverage([
            ("/api/patients", "GET", "page", "minimum"),
            ("/api/patients", "POST", "name", "min_length"),
        ])

        assert cov.total_rules == 9
        assert cov.covered_rules == 2

    def test_rule_coverage_to_dict(self):
        """测试规则覆盖率序列化"""
        contract = create_sample_contract()
        calc = CoverageCalculator(contract)
        cov = calc.calculate_rule_coverage([("/api/patients", "GET", "page", "minimum")])

        d = cov.to_dict()
        assert d["total"] == 9
        assert d["covered"] == 1
        assert len(d["uncovered"]) == 8


class TestCoverageCalculator:
    """覆盖率计算器综合测试"""

    def test_calculate_all(self):
        """测试完整覆盖率计算"""
        contract = create_sample_contract()
        calc = CoverageCalculator(contract)

        result = calc.calculate_all(
            tested_endpoints=[("/api/patients", "GET")],
            tested_parameters=[("/api/patients", "GET", "page")],
            tested_rules=[("/api/patients", "GET", "page", "minimum")]
        )

        assert "endpoint_coverage" in result
        assert "parameter_coverage" in result
        assert "rule_coverage" in result
        assert "overall_coverage_rate" in result
        assert result["endpoint_coverage"]["coverage_rate"] == pytest.approx(33.33, rel=1)
        assert result["parameter_coverage"]["coverage_rate"] == pytest.approx(20.0, rel=1)
        assert result["rule_coverage"]["coverage_rate"] == pytest.approx(12.5, rel=1)

    def test_get_coverage_gaps(self):
        """测试覆盖率缺口清单"""
        contract = create_sample_contract()
        calc = CoverageCalculator(contract)
        calc.calculate_all([])

        gaps = calc.get_coverage_gaps()
        assert len(gaps) > 0
        assert any("端点缺口" in g for g in gaps)
        assert any("参数缺口" in g for g in gaps)
        assert any("规则缺口" in g for g in gaps)

    def test_get_coverage_gaps_empty(self):
        """完全覆盖时无缺口"""
        contract = create_sample_contract()
        calc = CoverageCalculator(contract)
        calc.calculate_all(
            tested_endpoints=[
                ("/api/patients", "GET"),
                ("/api/patients", "POST"),
                ("/api/patients/{id}", "GET"),
            ],
            tested_parameters=[
                ("/api/patients", "GET", "page"),
                ("/api/patients", "GET", "size"),
                ("/api/patients", "POST", "name"),
                ("/api/patients", "POST", "age"),
                ("/api/patients", "POST", "gender"),
                ("/api/patients/{id}", "GET", "id"),
            ],
            tested_rules=[
                ("/api/patients", "GET", "page", "minimum"),
                ("/api/patients", "GET", "size", "minimum"),
                ("/api/patients", "GET", "size", "maximum"),
                ("/api/patients", "POST", "name", "min_length"),
                ("/api/patients", "POST", "name", "max_length"),
                ("/api/patients", "POST", "age", "minimum"),
                ("/api/patients", "POST", "age", "maximum"),
                ("/api/patients", "POST", "gender", "enum"),
                ("/api/patients/{id}", "GET", "id", "min_length"),
            ]
        )

        gaps = calc.get_coverage_gaps()
        assert len(gaps) == 0

    def test_generate_coverage_report(self):
        """测试覆盖率报告生成"""
        contract = create_sample_contract()
        calc = CoverageCalculator(contract)
        calc.calculate_all([("/api/patients", "GET")])

        report = calc.generate_coverage_report()
        assert "端点覆盖率" in report
        assert "参数覆盖率" in report
        assert "规则覆盖率" in report
        assert "综合覆盖率" in report

    def test_generate_coverage_report_not_calculated(self):
        """未计算时报错"""
        contract = create_sample_contract()
        calc = CoverageCalculator(contract)

        report = calc.generate_coverage_report()
        assert "请先调用 calculate_all" in report


class TestCoverageBuilder:
    """覆盖率构建器测试"""

    def test_add_tested_endpoint(self):
        """测试添加已测试端点"""
        contract = create_sample_contract()
        builder = CoverageBuilder(contract)

        builder.add_tested_endpoint("/api/patients", "GET")
        builder.add_tested_endpoint("/api/patients/{id}", "GET")

        assert len(builder.tested_endpoints) == 2

    def test_add_tested_parameter(self):
        """测试添加已测试参数"""
        contract = create_sample_contract()
        builder = CoverageBuilder(contract)

        builder.add_tested_parameter("/api/patients", "page")
        builder.add_tested_parameter("/api/patients", "size")

        assert len(builder.tested_parameters) == 2

    def test_add_tested_rule(self):
        """测试添加已测试规则"""
        contract = create_sample_contract()
        builder = CoverageBuilder(contract)

        builder.add_tested_rule("/api/patients", "page", "minimum")
        builder.add_tested_rule("/api/patients", "name", "min_length")

        assert len(builder.tested_rules) == 2

    def test_build_full(self):
        """测试完整构建"""
        contract = create_sample_contract()
        builder = CoverageBuilder(contract)

        builder.add_tested_endpoint("/api/patients", "GET")
        builder.add_tested_parameter("/api/patients", "page")
        builder.add_tested_rule("/api/patients", "page", "minimum")

        result = builder.build()

        assert result["endpoint_coverage"]["covered"] == 1
        assert result["parameter_coverage"]["covered"] == 1
        assert result["rule_coverage"]["covered"] == 1

    def test_deduplication(self):
        """测试去重"""
        contract = create_sample_contract()
        builder = CoverageBuilder(contract)

        builder.add_tested_endpoint("/api/patients", "GET")
        builder.add_tested_endpoint("/api/patients", "GET")  # 重复
        builder.add_tested_endpoint("/api/patients", "get")  # 大小写重复

        assert len(builder.tested_endpoints) == 1


class TestCoverageWithEmptyContract:
    """空契约测试"""

    def test_empty_contract_endpoints(self):
        """空契约的端点覆盖率"""
        contract = Contract(name="Empty", version="1.0", endpoints=[])
        calc = CoverageCalculator(contract)
        cov = calc.calculate_endpoint_coverage([])

        assert cov.total_endpoints == 0
        assert cov.covered_endpoints == 0
        assert cov.coverage_rate == 0.0

    def test_empty_contract_parameters(self):
        """空契约的参数覆盖率"""
        contract = Contract(name="Empty", version="1.0", endpoints=[])
        calc = CoverageCalculator(contract)
        cov = calc.calculate_parameter_coverage([])

        assert cov.total_parameters == 0
        assert cov.covered_parameters == 0
        assert cov.coverage_rate == 0.0

    def test_empty_contract_rules(self):
        """空契约的规则覆盖率"""
        contract = Contract(name="Empty", version="1.0", endpoints=[])
        calc = CoverageCalculator(contract)
        cov = calc.calculate_rule_coverage([])

        assert cov.total_rules == 0
        assert cov.covered_rules == 0
        assert cov.coverage_rate == 0.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])