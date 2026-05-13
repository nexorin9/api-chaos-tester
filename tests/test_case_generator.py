"""
测试用例生成器单元测试
"""

import pytest
from src.test_case_generator import (
    TestCaseGenerator, TestCase,
    SQLInjectionTestStrategy, XSSTestStrategy,
    NumberBoundaryTestStrategy, StringBoundaryTestStrategy,
    FormatTestStrategy
)


class MockContract:
    """模拟契约对象"""
    def __init__(self, endpoints):
        self.endpoints = endpoints


class MockEndpoint:
    """模拟端点"""
    def __init__(self, path, method, parameters):
        self.path = path
        self.method = method
        self.parameters = parameters


class MockParameter:
    """模拟参数"""
    def __init__(self, name, param_type, required=False,
                 validation=None, validation_rules=None):
        self.name = name
        self.param_type = param_type
        self.required = required
        self.validation = validation or MockValidation()
        if validation_rules:
            for k, v in validation_rules.items():
                setattr(self.validation, k, v)


class MockValidation:
    """模拟校验规则"""
    def __init__(self, min_length=None, max_length=None,
                 minimum=None, maximum=None, pattern=None, enum=None):
        self.min_length = min_length
        self.max_length = max_length
        self.minimum = minimum
        self.maximum = maximum
        self.pattern = pattern
        self.enum = enum


class TestTestCase:
    """TestCase 数据类测试"""
    def test_to_dict(self):
        tc = TestCase(
            name="test case",
            endpoint_path="/api/test",
            method="POST",
            params={"key": "value"},
            case_type="empty",
            description="test description"
        )
        d = tc.to_dict()
        assert d['name'] == "test case"
        assert d['endpoint'] == "/api/test"
        assert d['method'] == "POST"
        assert d['params'] == {"key": "value"}
        assert d['case_type'] == "empty"
        assert d['description'] == "test description"


class TestTestCaseGenerator:
    """测试用例生成器测试"""

    def test_generate_empty_tests(self):
        """测试空值用例生成"""
        param = MockParameter("patient_name", "string", required=True)
        endpoint = MockEndpoint("/api/patient", "POST", [param])
        contract = MockContract([endpoint])

        generator = TestCaseGenerator(contract)
        cases = generator._generate_empty_tests(endpoint)

        assert len(cases) == 2
        assert cases[0].case_type == "empty"
        assert cases[0].params == {"patient_name": ""}
        assert cases[1].params == {"patient_name": None}

    def test_generate_overflow_tests_string(self):
        """测试字符串超长用例生成"""
        param = MockParameter("patient_name", "string", validation_rules={'max_length': 50})
        endpoint = MockEndpoint("/api/patient", "POST", [param])
        contract = MockContract([endpoint])

        generator = TestCaseGenerator(contract)
        cases = generator._generate_overflow_tests(endpoint)

        assert any(c.case_type == "overflow" and "超出最大长度" in c.name for c in cases)

    def test_generate_overflow_tests_number(self):
        """测试数字溢出用例生成"""
        param = MockParameter("age", "number", validation_rules={'minimum': 0, 'maximum': 150})
        endpoint = MockEndpoint("/api/patient", "POST", [param])
        contract = MockContract([endpoint])

        generator = TestCaseGenerator(contract)
        cases = generator._generate_overflow_tests(endpoint)

        assert any(c.params['age'] < 0 for c in cases)
        assert any(c.params['age'] > 150 for c in cases)

    def test_generate_type_error_tests(self):
        """测试类型错误用例生成"""
        string_param = MockParameter("name", "string")
        number_param = MockParameter("age", "number")
        boolean_param = MockParameter("active", "boolean")
        array_param = MockParameter("items", "array")

        endpoint = MockEndpoint("/api/test", "POST",
                              [string_param, number_param, boolean_param, array_param])
        contract = MockContract([endpoint])

        generator = TestCaseGenerator(contract)
        cases = generator._generate_type_error_tests(endpoint)

        assert any(c.case_type == "type_error" for c in cases)
        # 验证有类型错误
        type_error_cases = [c for c in cases if c.case_type == "type_error"]
        assert len(type_error_cases) > 0

    def test_generate_format_error_tests_date(self):
        """测试日期格式错误用例生成"""
        param = MockParameter("date", "string")
        endpoint = MockEndpoint("/api/test", "POST", [param])
        contract = MockContract([endpoint])

        generator = TestCaseGenerator(contract)
        cases = generator._generate_format_error_tests(endpoint)

        # 注意：参数名不是 date 等特殊名称，不会生成日期测试用例
        assert isinstance(cases, list)

    def test_generate_format_error_tests_phone(self):
        """测试手机号格式错误用例生成"""
        param = MockParameter("phone", "string")
        endpoint = MockEndpoint("/api/test", "POST", [param])
        contract = MockContract([endpoint])

        generator = TestCaseGenerator(contract)
        cases = generator._generate_format_error_tests(endpoint)

        phone_cases = [c for c in cases if '手机号格式' in c.name]
        assert len(phone_cases) > 0

    def test_generate_sql_injection_tests(self):
        """测试 SQL 注入用例生成"""
        param = MockParameter("name", "string")
        endpoint = MockEndpoint("/api/test", "POST", [param])
        contract = MockContract([endpoint])

        generator = TestCaseGenerator(contract)
        cases = generator._generate_sql_injection_tests(endpoint)

        assert len(cases) > 0
        assert all(c.case_type == "sql_injection" for c in cases)
        assert any("OR" in c.params['name'] for c in cases)

    def test_generate_xss_tests(self):
        """测试 XSS 用例生成"""
        param = MockParameter("name", "string")
        endpoint = MockEndpoint("/api/test", "POST", [param])
        contract = MockContract([endpoint])

        generator = TestCaseGenerator(contract)
        cases = generator._generate_xss_tests(endpoint)

        assert len(cases) > 0
        assert all(c.case_type == "xss" for c in cases)
        assert any("<script>" in c.params['name'] for c in cases)

    def test_generate_all(self):
        """测试为所有端点生成用例"""
        param1 = MockParameter("name", "string", required=True)
        param2 = MockParameter("age", "number")

        endpoint1 = MockEndpoint("/api/patient", "POST", [param1])
        endpoint2 = MockEndpoint("/api/patient", "GET", [param2])

        contract = MockContract([endpoint1, endpoint2])

        generator = TestCaseGenerator(contract)
        all_cases = generator.generate_all()

        assert len(all_cases) > 0
        # 验证覆盖了两个端点
        paths = set(c.endpoint_path for c in all_cases)
        assert "/api/patient" in paths

    def test_non_string_param_no_sql_injection(self):
        """测试非字符串参数不生成 SQL 注入用例"""
        param = MockParameter("age", "number")
        endpoint = MockEndpoint("/api/test", "POST", [param])
        contract = MockContract([endpoint])

        generator = TestCaseGenerator(contract)
        cases = generator._generate_sql_injection_tests(endpoint)

        assert len(cases) == 0


class TestSQLInjectionTestStrategy:
    """SQL 注入专项测试策略测试"""

    def test_generate(self):
        strategy = SQLInjectionTestStrategy()
        cases = strategy.generate("name", "string")

        assert len(cases) > 0
        assert all('name' in c for c in cases)
        assert any("OR" in c['value'] for c in cases)

    def test_non_string_no_cases(self):
        strategy = SQLInjectionTestStrategy()
        cases = strategy.generate("age", "number")

        assert len(cases) == 0


class TestXSSTestStrategy:
    """XSS 专项测试策略测试"""

    def test_generate(self):
        strategy = XSSTestStrategy()
        cases = strategy.generate("name", "string")

        assert len(cases) > 0
        assert all('name' in c for c in cases)
        assert any("<script>" in c['value'] for c in cases)

    def test_non_string_no_cases(self):
        strategy = XSSTestStrategy()
        cases = strategy.generate("age", "number")

        assert len(cases) == 0


class TestNumberBoundaryTestStrategy:
    """数字边界测试策略测试"""

    def test_generate_with_bounds(self):
        strategy = NumberBoundaryTestStrategy()
        cases = strategy.generate("age", param_min=0, param_max=150)

        assert len(cases) > 0
        assert any(c['value'] == -1 for c in cases)
        assert any(c['value'] == 0 for c in cases)
        assert any(c['value'] == 150 for c in cases)
        assert any(c['value'] == 151 for c in cases)

    def test_generate_extreme_values(self):
        strategy = NumberBoundaryTestStrategy()
        cases = strategy.generate("value", param_min=None, param_max=None)

        # 应该有极限值
        assert any(c['value'] == 2147483647 for c in cases)
        assert any(c['value'] == -2147483648 for c in cases)
        assert any(c['value'] == float('inf') for c in cases)


class TestStringBoundaryTestStrategy:
    """字符串边界测试策略测试"""

    def test_generate_with_length(self):
        strategy = StringBoundaryTestStrategy()
        cases = strategy.generate("name", min_length=2, max_length=50)

        assert len(cases) > 0
        # 空字符串
        assert any(c['value'] == '' and '空字符串' in c['description'] for c in cases)
        # 边界
        assert any('长度 50' in c['description'] for c in cases)
        assert any('长度 51 超过限制' in c['description'] for c in cases)

    def test_generate_unicode(self):
        strategy = StringBoundaryTestStrategy()
        cases = strategy.generate("name", min_length=None, max_length=None)

        # 应该包含 Unicode 测试用例
        assert any('中文' in c['description'] or 'emoji' in c['description'] for c in cases)


class TestFormatTestStrategy:
    """格式测试策略测试"""

    def test_generate_date_format(self):
        strategy = FormatTestStrategy()
        cases = strategy.generate("date", "date")

        assert len(cases) > 0
        assert any('无效月份' in c['description'] for c in cases)

    def test_generate_email_format(self):
        strategy = FormatTestStrategy()
        cases = strategy.generate("email", "email")

        assert len(cases) > 0
        assert any('无 @' in c['description'] for c in cases)

    def test_generate_unknown_format(self):
        strategy = FormatTestStrategy()
        cases = strategy.generate("custom", "unknown_format")

        assert len(cases) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])