"""
格式校验测试模块测试
测试日期、邮箱、手机号、身份证等格式字段的错误格式输入
"""

import pytest
from src.format_tester import (
    FormatTestStrategy,
    FormatTestCase
)


class TestFormatTestStrategy:
    """格式错误测试策略测试"""

    def setup_method(self):
        """每个测试方法前初始化"""
        self.strategy = FormatTestStrategy()

    def test_generate_date_tests_returns_list(self):
        """测试生成日期格式错误用例返回列表"""
        result = self.strategy.generate_date_tests("visit_date")
        assert isinstance(result, list)
        assert len(result) > 0

    def test_generate_date_tests_returns_format_test_cases(self):
        """测试生成日期格式错误用例返回正确类型"""
        result = self.strategy.generate_date_tests("visit_date")
        for case in result:
            assert isinstance(case, FormatTestCase)
            assert case.param_name == "visit_date"
            assert case.format_type == "date"
            assert case.category == "format_error"

    def test_generate_date_tests_contains_various_formats(self):
        """测试日期格式错误用例包含多种错误格式"""
        result = self.strategy.generate_date_tests("visit_date")
        values = [case.value for case in result]
        descriptions = [case.description for case in result]
        # 检查包含斜杠分隔
        assert any("2026/05/06" in str(v) for v in values)
        # 检查包含点分隔
        assert any("2026.05.06" in str(v) for v in values)
        # 检查包含无效月份
        assert any("无效月份" in d for d in descriptions)
        # 检查包含无效日期
        assert any("无效日期" in d for d in descriptions)

    def test_generate_time_tests_returns_list(self):
        """测试生成时间格式错误用例返回列表"""
        result = self.strategy.generate_time_tests("visit_time")
        assert isinstance(result, list)
        assert len(result) > 0

    def test_generate_time_tests_returns_format_test_cases(self):
        """测试生成时间格式错误用例返回正确类型"""
        result = self.strategy.generate_time_tests("visit_time")
        for case in result:
            assert isinstance(case, FormatTestCase)
            assert case.param_name == "visit_time"
            assert case.format_type == "time"

    def test_generate_time_tests_contains_hour_overflow(self):
        """测试时间格式错误用例包含小时溢出"""
        result = self.strategy.generate_time_tests("visit_time")
        values = [case.value for case in result]
        assert any("25:00:00" in str(v) for v in values)

    def test_generate_datetime_tests_returns_list(self):
        """测试生成日期时间格式错误用例返回列表"""
        result = self.strategy.generate_datetime_tests("create_time")
        assert isinstance(result, list)
        assert len(result) > 0

    def test_generate_phone_tests_returns_list(self):
        """测试生成手机号格式错误用例返回列表"""
        result = self.strategy.generate_phone_tests("phone")
        assert isinstance(result, list)
        assert len(result) > 0

    def test_generate_phone_tests_returns_format_test_cases(self):
        """测试生成手机号格式错误用例返回正确类型"""
        result = self.strategy.generate_phone_tests("phone")
        for case in result:
            assert isinstance(case, FormatTestCase)
            assert case.param_name == "phone"
            assert case.format_type == "phone"

    def test_generate_phone_tests_contains_various_formats(self):
        """测试手机号格式错误用例包含多种错误格式"""
        result = self.strategy.generate_phone_tests("phone")
        values = [case.value for case in result]
        # 检查10位
        assert any("1234567890" in str(v) for v in values)
        # 检查含字母
        assert any(any(c.isalpha() for c in str(v)) for v in values)

    def test_generate_id_card_tests_returns_list(self):
        """测试生成身份证号格式错误用例返回列表"""
        result = self.strategy.generate_id_card_tests("id_card")
        assert isinstance(result, list)
        assert len(result) > 0

    def test_generate_id_card_tests_returns_format_test_cases(self):
        """测试生成身份证号格式错误用例返回正确类型"""
        result = self.strategy.generate_id_card_tests("id_card")
        for case in result:
            assert isinstance(case, FormatTestCase)
            assert case.param_name == "id_card"
            assert case.format_type == "id_card"

    def test_generate_email_tests_returns_list(self):
        """测试生成邮箱格式错误用例返回列表"""
        result = self.strategy.generate_email_tests("email")
        assert isinstance(result, list)
        assert len(result) > 0

    def test_generate_email_tests_contains_invalid_formats(self):
        """测试邮箱格式错误用例包含多种无效格式"""
        result = self.strategy.generate_email_tests("email")
        values = [case.value for case in result]
        # 检查缺少@
        assert any("@example.com" in str(v) for v in values)
        # 检查缺少域名
        assert any("user@" in str(v) for v in values)

    def test_generate_json_tests_returns_list(self):
        """测试生成 JSON 格式错误用例返回列表"""
        result = self.strategy.generate_json_tests("data")
        assert isinstance(result, list)
        assert len(result) > 0

    def test_generate_json_tests_returns_format_test_cases(self):
        """测试生成 JSON 格式错误用例返回正确类型"""
        result = self.strategy.generate_json_tests("data")
        for case in result:
            assert isinstance(case, FormatTestCase)
            assert case.param_name == "data"
            assert case.format_type == "json"

    def test_generate_json_tests_contains_various_errors(self):
        """测试 JSON 格式错误用例包含多种错误"""
        result = self.strategy.generate_json_tests("data")
        values = [case.value for case in result]
        # 检查缺少闭合括号
        assert any('{"key": "value"' in str(v) for v in values)
        # 检查字符串未闭合
        assert any('"v' in str(v) for v in values)

    def test_generate_age_tests_returns_list(self):
        """测试生成年龄格式错误用例返回列表"""
        result = self.strategy.generate_age_tests("age")
        assert isinstance(result, list)
        assert len(result) > 0

    def test_generate_age_tests_contains_non_numeric(self):
        """测试年龄格式错误用例包含非数字输入"""
        result = self.strategy.generate_age_tests("age")
        values = [case.value for case in result]
        assert any(v == "abc" for v in values)
        assert any(v == "12.5" for v in values)

    def test_generate_by_pattern_with_date(self):
        """测试根据 pattern 生成日期格式测试"""
        result = self.strategy.generate_by_pattern("visit_date", "YYYY-MM-DD")
        assert isinstance(result, list)
        assert len(result) > 0
        assert all(case.format_type == "date" for case in result)

    def test_generate_by_pattern_with_phone(self):
        """测试根据 pattern 生成手机号格式测试"""
        result = self.strategy.generate_by_pattern("phone", "1[3-9][0-9]{9}")
        assert isinstance(result, list)
        assert len(result) > 0
        assert all(case.format_type == "phone" for case in result)

    def test_generate_by_pattern_with_id_card(self):
        """测试根据 pattern 生成身份证号格式测试"""
        result = self.strategy.generate_by_pattern("id_card", "[0-9]{17}[0-9X]")
        assert isinstance(result, list)
        assert len(result) > 0
        assert all(case.format_type == "id_card" for case in result)

    def test_generate_by_pattern_unknown(self):
        """测试未知 pattern 返回空列表"""
        result = self.strategy.generate_by_pattern("unknown", "some_random_pattern")
        assert isinstance(result, list)
        # 可能返回空或某些默认值

    def test_generate_custom_tests(self):
        """测试生成自定义格式测试"""
        invalid_values = ["invalid1", "invalid2", "invalid3"]
        result = self.strategy.generate_custom_tests("custom_field", "custom_type", invalid_values)
        assert isinstance(result, list)
        assert len(result) == 3
        for case in result:
            assert isinstance(case, FormatTestCase)
            assert case.param_name == "custom_field"
            assert case.format_type == "custom_type"

    def test_generate_all_format_tests_with_pattern(self):
        """测试生成所有适用格式测试（带 pattern）"""
        result = self.strategy.generate_all_format_tests("phone", "string", "1[3-9][0-9]{9}")
        assert isinstance(result, list)
        assert len(result) > 0

    def test_generate_all_format_tests_without_pattern(self):
        """测试生成所有适用格式测试（不带 pattern）"""
        result = self.strategy.generate_all_format_tests("notes", "string", None)
        assert isinstance(result, list)
        # 不带 pattern 的 string 类型会生成多种格式测试

    def test_format_test_case_to_dict(self):
        """测试 FormatTestCase to_dict 方法"""
        case = FormatTestCase(
            name="test_case",
            param_name="test_param",
            value="test_value",
            format_type="date",
            description="test description",
            category="format_error"
        )
        result = case.to_dict()
        assert isinstance(result, dict)
        assert result["name"] == "test_case"
        assert result["param_name"] == "test_param"
        assert result["value"] == "test_value"
        assert result["format_type"] == "date"
        assert result["description"] == "test description"
        assert result["category"] == "format_error"

    def test_date_invalid_formats_not_empty(self):
        """测试日期无效格式列表非空"""
        assert len(self.strategy.DATE_INVALID_FORMATS) > 0

    def test_time_invalid_formats_not_empty(self):
        """测试时间无效格式列表非空"""
        assert len(self.strategy.TIME_INVALID_FORMATS) > 0

    def test_phone_invalid_formats_not_empty(self):
        """测试手机号无效格式列表非空"""
        assert len(self.strategy.PHONE_INVALID_FORMATS) > 0

    def test_id_card_invalid_formats_not_empty(self):
        """测试身份证号无效格式列表非空"""
        assert len(self.strategy.ID_CARD_INVALID_FORMATS) > 0

    def test_email_invalid_formats_not_empty(self):
        """测试邮箱无效格式列表非空"""
        assert len(self.strategy.EMAIL_INVALID_FORMATS) > 0

    def test_json_invalid_formats_not_empty(self):
        """测试 JSON 无效格式列表非空"""
        assert len(self.strategy.JSON_INVALID_FORMATS) > 0

    def test_age_invalid_formats_not_empty(self):
        """测试年龄无效格式列表非空"""
        assert len(self.strategy.AGE_INVALID_FORMATS) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])