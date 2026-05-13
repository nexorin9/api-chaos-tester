"""
SQL 注入检测器单元测试
"""

import pytest
from src.sql_injection_tester import (
    SQLInjectionTestStrategy,
    SQLInjectionTestCase
)


class TestSQLInjectionTestStrategy:
    """SQL 注入测试策略测试"""

    def test_generate_returns_list(self):
        """测试 generate 返回列表"""
        strategy = SQLInjectionTestStrategy()
        result = strategy.generate("username", "string")
        assert isinstance(result, list)

    def test_generate_non_string_param_returns_empty(self):
        """测试非字符串类型参数返回空列表"""
        strategy = SQLInjectionTestStrategy()
        result = strategy.generate("count", "integer")
        assert result == []

    def test_generate_count(self):
        """测试生成用例数量"""
        strategy = SQLInjectionTestStrategy()
        result = strategy.generate("username", "string")
        assert len(result) > 0

    def test_generate_all_cases_have_required_fields(self):
        """测试所有用例包含必需字段"""
        strategy = SQLInjectionTestStrategy()
        cases = strategy.generate("username", "string")
        for case in cases:
            assert hasattr(case, 'param_name')
            assert hasattr(case, 'payload')
            assert hasattr(case, 'description')
            assert hasattr(case, 'severity')
            assert case.param_name == "username"

    def test_generate_by_category(self):
        """测试按类别生成"""
        strategy = SQLInjectionTestStrategy()
        cases = strategy.generate_by_category("username", "tautology")
        assert len(cases) > 0
        # 检查是否包含常见的恒真模式描述
        tautology_patterns = ["恒真", "恒等", "绕过"]
        assert any(any(p in c.description for p in tautology_patterns) for c in cases)

    def test_generate_by_category_unknown_returns_empty(self):
        """测试未知类别返回空列表"""
        strategy = SQLInjectionTestStrategy()
        cases = strategy.generate_by_category("username", "unknown_category")
        assert cases == []

    def test_generate_high_severity_only(self):
        """测试仅生成高危用例"""
        strategy = SQLInjectionTestStrategy()
        cases = strategy.generate_high_severity_only("username")
        assert len(cases) > 0
        assert all(c.severity == "high" for c in cases)

    def test_severity_mapping_drop_table(self):
        """测试 DROP TABLE 严重性为 high"""
        cases = SQLInjectionTestStrategy().generate("test", "string")
        drop_cases = [c for c in cases if "DROP" in c.description and "表" in c.description]
        assert len(drop_cases) > 0
        assert all(c.severity == "high" for c in drop_cases)

    def test_severity_mapping_union_select(self):
        """测试 UNION SELECT 严重性为 medium"""
        cases = SQLInjectionTestStrategy().generate("test", "string")
        union_cases = [c for c in cases if "UNION" in c.description and "password" not in c.description]
        if union_cases:
            assert all(c.severity in ["medium", "low"] for c in union_cases)

    def test_severity_mapping_order_by(self):
        """测试 ORDER BY 严重性为 low"""
        cases = SQLInjectionTestStrategy().generate("test", "string")
        order_cases = [c for c in cases if "ORDER BY" in c.description]
        if order_cases:
            assert all(c.severity == "low" for c in order_cases)

    def test_get_all_payloads(self):
        """测试获取所有 payload"""
        strategy = SQLInjectionTestStrategy()
        payloads = strategy.get_all_payloads()
        assert isinstance(payloads, list)
        assert len(payloads) > 0
        assert "' OR '1'='1" in payloads

    def test_get_payload_count(self):
        """测试获取 payload 总数"""
        strategy = SQLInjectionTestStrategy()
        count = strategy.get_payload_count()
        assert count > 30  # 应该有 30+ 个 payload

    def test_common_sql_injection_patterns_covered(self):
        """测试常见 SQL 注入模式都被覆盖"""
        strategy = SQLInjectionTestStrategy()
        payloads = strategy.get_all_payloads()

        common_patterns = [
            "' OR '1'='1",
            "' OR '1'='1' --",
            "'; DROP TABLE",
            "UNION SELECT",
            "admin' --",
        ]

        for pattern in common_patterns:
            assert any(pattern in p for p in payloads), f"Missing pattern: {pattern}"

    def test_encoding_variations(self):
        """测试编码变体"""
        cases = SQLInjectionTestStrategy().generate_by_category("test", "encoding")
        assert len(cases) > 0

    def test_auth_bypass_patterns(self):
        """测试认证绕过模式"""
        cases = SQLInjectionTestStrategy().generate_by_category("test", "auth_bypass")
        assert len(cases) > 5  # 应该有多个认证绕过模式

    def test_union_injection_patterns(self):
        """测试 UNION 注入模式"""
        cases = SQLInjectionTestStrategy().generate_by_category("test", "union")
        assert len(cases) > 3  # 应该有多个 UNION 模式

    def test_data_manipulation_patterns(self):
        """测试数据操作模式"""
        cases = SQLInjectionTestStrategy().generate_by_category("test", "data_manipulation")
        assert len(cases) > 3  # 应该有多个数据操作模式


class TestSQLInjectionTestCase:
    """SQL 注入测试用例数据类测试"""

    def test_create_case(self):
        """测试创建测试用例"""
        case = SQLInjectionTestCase(
            param_name="username",
            payload="' OR '1'='1",
            description="恒真条件",
            severity="medium"
        )
        assert case.param_name == "username"
        assert case.payload == "' OR '1'='1"
        assert case.description == "恒真条件"
        assert case.severity == "medium"

    def test_default_severity(self):
        """测试默认严重性"""
        case = SQLInjectionTestCase(
            param_name="username",
            payload="' OR '1'='1",
            description="恒真条件"
        )
        assert case.severity == "high"  # 默认是 high


if __name__ == "__main__":
    pytest.main([__file__, "-v"])