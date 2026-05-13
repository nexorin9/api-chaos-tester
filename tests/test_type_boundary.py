"""
类型边界测试模块测试
对 number/integer 类型参数进行边界值测试，对 string 类型进行长度边界测试
"""

import pytest
from src.type_boundary_tester import (
    NumberBoundaryTestStrategy,
    StringBoundaryTestStrategy,
    TypeBoundaryTester,
    BoundaryTestCase
)


class TestNumberBoundaryTestStrategy:
    """数字边界值测试策略测试"""

    def setup_method(self):
        """每个测试方法前初始化"""
        self.strategy = NumberBoundaryTestStrategy()

    def test_generate_returns_list(self):
        """测试 generate 返回列表"""
        result = self.strategy.generate("age")
        assert isinstance(result, list)

    def test_generate_returns_boundary_cases(self):
        """测试 generate 返回边界测试用例"""
        result = self.strategy.generate("age")
        assert len(result) > 0
        for case in result:
            assert isinstance(case, BoundaryTestCase)
            assert case.param_name == "age"
            assert case.category == "number_boundary"

    def test_generate_with_min_and_max(self):
        """测试带最小最大值参数"""
        result = self.strategy.generate("age", param_min=0, param_max=120)
        assert len(result) > 0
        # 检查是否包含小于最小值、大于最大值的用例
        names = [case.name for case in result]
        assert any("小于最小值" in name for name in names)
        assert any("大于最大值" in name for name in names)

    def test_generate_includes_basic_values(self):
        """测试包含基本边界值"""
        result = self.strategy.generate("count")
        values = [case.value for case in result]
        assert -1 in values
        assert 0 in values
        assert 1 in values

    def test_generate_includes_limit_values(self):
        """测试包含系统极限值"""
        result = self.strategy.generate("count")
        values = [case.value for case in result]
        assert 2147483647 in values  # INT_MAX
        assert -2147483648 in values  # INT_MIN

    def test_generate_includes_scientific_notation(self):
        """测试包含科学计数法"""
        result = self.strategy.generate("amount")
        values = [case.value for case in result]
        assert 1e-10 in values
        assert 1e10 in values

    def test_generate_includes_special_floats(self):
        """测试包含特殊浮点值"""
        result = self.strategy.generate("ratio")
        values = [case.value for case in result]
        assert float('inf') in values
        assert float('-inf') in values
        # NaN 比较需要特殊处理
        assert any(v != v and case.description == 'NaN' for v, case in zip(values, result))

    def test_generate_integer_only(self):
        """测试仅生成整数边界用例"""
        result = self.strategy.generate_integer_only("age")
        assert len(result) > 0
        for case in result:
            assert isinstance(case.value, int)
            assert case.category == "number_boundary"

    def test_generate_integer_only_with_bounds(self):
        """测试仅整数边界用例带范围"""
        result = self.strategy.generate_integer_only("age", param_min=0, param_max=150)
        names = [case.name for case in result]
        assert any("小于最小值" in name for name in names)
        assert any("大于最大值" in name for name in names)


class TestStringBoundaryTestStrategy:
    """字符串边界值测试策略测试"""

    def setup_method(self):
        """每个测试方法前初始化"""
        self.strategy = StringBoundaryTestStrategy()

    def test_generate_returns_list(self):
        """测试 generate 返回列表"""
        result = self.strategy.generate("username")
        assert isinstance(result, list)

    def test_generate_returns_boundary_cases(self):
        """测试 generate 返回边界测试用例"""
        result = self.strategy.generate("username")
        assert len(result) > 0
        for case in result:
            assert isinstance(case, BoundaryTestCase)
            assert case.param_name == "username"
            assert case.category == "string_boundary"

    def test_generate_includes_empty_string(self):
        """测试包含空字符串"""
        result = self.strategy.generate("name")
        values = [case.value for case in result]
        assert '' in values

    def test_generate_includes_single_char(self):
        """测试包含单字符"""
        result = self.strategy.generate("name")
        values = [case.value for case in result]
        assert 'A' in values
        assert '中' in values

    def test_generate_includes_special_chars(self):
        """测试包含特殊字符"""
        result = self.strategy.generate("input")
        values = [case.value for case in result]
        assert '\n\t\r' in values
        assert '\x00\xFF' in values
        assert '"' in values
        assert '\\' in values

    def test_generate_with_max_length(self):
        """测试带最大长度参数"""
        result = self.strategy.generate("code", max_length=10)
        assert len(result) > 0
        # 检查是否包含等于 max_length 和超过 max_length 的用例
        names = [case.name for case in result]
        descriptions = [case.description for case in result]
        assert any("长度等于 max_length" in name for name in names)
        assert any("超过" in desc or "max_length + 1" in name for desc, name in zip(descriptions, names))

    def test_generate_includes_overflow_strings(self):
        """测试包含超长字符串"""
        result = self.strategy.generate("description")
        lengths = [len(case.value) for case in result]
        assert 1000 in lengths
        assert 10000 in lengths
        assert 100000 in lengths

    def test_generate_includes_unicode(self):
        """测试包含 Unicode 超长"""
        result = self.strategy.generate("text")
        values = [case.value for case in result]
        # 检查是否包含中文超长和 emoji 超长
        has_chinese = any('中' in str(v) and len(v) > 10 for v in values)
        has_emoji = any('😀' in str(v) for v in values)
        assert has_chinese
        assert has_emoji


class TestTypeBoundaryTester:
    """类型边界测试执行器测试"""

    def setup_method(self):
        """每个测试方法前初始化"""
        self.tester = TypeBoundaryTester()

    def test_generate_number_tests(self):
        """测试生成数字边界测试用例"""
        result = self.tester.generate_number_tests("age", 0, 120)
        assert len(result) > 0
        assert all(case.category == "number_boundary" for case in result)

    def test_generate_string_tests(self):
        """测试生成字符串边界测试用例"""
        result = self.tester.generate_string_tests("username", 1, 50)
        assert len(result) > 0
        assert all(case.category == "string_boundary" for case in result)

    def test_generate_for_param_number_type(self):
        """测试根据参数类型生成数字边界用例"""
        result = self.tester.generate_for_param("age", "number", param_min=0, param_max=120)
        assert len(result) > 0
        assert all(case.category == "number_boundary" for case in result)

    def test_generate_for_param_integer_type(self):
        """测试根据参数类型生成整数边界用例"""
        result = self.tester.generate_for_param("count", "integer")
        assert len(result) > 0
        assert all(case.category == "number_boundary" for case in result)

    def test_generate_for_param_string_type(self):
        """测试根据参数类型生成字符串边界用例"""
        result = self.tester.generate_for_param("name", "string", max_length=100)
        assert len(result) > 0
        assert all(case.category == "string_boundary" for case in result)

    def test_generate_for_param_str_type(self):
        """测试根据参数类型生成字符串边界用例（str 类型）"""
        result = self.tester.generate_for_param("name", "str")
        assert len(result) > 0
        assert all(case.category == "string_boundary" for case in result)

    def test_generate_for_param_unsupported_type(self):
        """测试不支持的类型返回空列表"""
        result = self.tester.generate_for_param("data", "array")
        assert result == []
        result = self.tester.generate_for_param("flag", "boolean")
        assert result == []


class TestBoundaryTestCase:
    """边界测试用例数据类测试"""

    def test_to_dict(self):
        """测试转换为字典"""
        case = BoundaryTestCase(
            name="age: 负数",
            param_name="age",
            value=-1,
            description="负数",
            category="number_boundary"
        )
        d = case.to_dict()
        assert d['name'] == "age: 负数"
        assert d['param_name'] == "age"
        assert d['value'] == -1
        assert d['description'] == "负数"
        assert d['category'] == "number_boundary"

    def test_category_values(self):
        """测试 category 有效值"""
        case = BoundaryTestCase(
            name="test",
            param_name="param",
            value="value",
            description="desc",
            category="number_boundary"
        )
        assert case.category == "number_boundary"

        case.category = "string_boundary"
        assert case.category == "string_boundary"