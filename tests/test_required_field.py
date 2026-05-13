"""
必填参数缺失测试模块 - 单元测试
"""

import pytest
from src.required_field_tester import (
    MissingFieldTestCase,
    RequiredFieldTestStrategy,
)


class TestMissingFieldTestCase:
    """测试 MissingFieldTestCase 数据类"""

    def test_create_missing_field_test_case(self):
        """测试创建缺失必填字段测试用例"""
        case = MissingFieldTestCase(
            param_name='patient_id',
            omitted_params=['patient_id'],
            original_params={'patient_id': 'P12345', 'name': '张三'},
            description='缺失必填字段 patient_id'
        )
        assert case.param_name == 'patient_id'
        assert 'patient_id' in case.omitted_params
        assert case.original_params['name'] == '张三'
        assert case.category == 'required_field'

    def test_to_dict(self):
        """测试转换为字典"""
        case = MissingFieldTestCase(
            param_name='patient_id',
            omitted_params=['patient_id'],
            original_params={'patient_id': 'P12345'},
            description='缺失必填字段'
        )
        result = case.to_dict()
        assert isinstance(result, dict)
        assert result['param_name'] == 'patient_id'
        assert result['category'] == 'required_field'


class TestRequiredFieldTestStrategy:
    """测试 RequiredFieldTestStrategy 类"""

    def setup_method(self):
        """设置测试数据"""
        self.strategy = RequiredFieldTestStrategy()
        self.sample_params = {
            'patient_id': 'P12345',
            'name': '张三',
            'age': 30,
            'department': '心内科'
        }
        self.required_fields = ['patient_id', 'name', 'department']

    def test_generate_single_omission(self):
        """测试生成单个字段缺失用例"""
        cases = self.strategy.generate(
            param_name='patient_id',
            params=self.sample_params,
            required_fields=self.required_fields
        )
        assert len(cases) == 3  # 3 个必填字段

        # 检查 patient_id 缺失的情况
        patient_id_cases = [c for c in cases if c.param_name == 'patient_id']
        assert len(patient_id_cases) == 1
        assert 'patient_id' not in patient_id_cases[0].omitted_params

    def test_generate_all_combinations(self):
        """测试生成所有必填字段缺失用例"""
        cases = self.strategy.generate_all_combinations(
            params=self.sample_params,
            required_fields=self.required_fields
        )
        assert len(cases) == 3  # 3 个必填字段各自缺失

        # 验证每个 case 的 omitted_params 不包含对应的 param_name
        for case in cases:
            assert case.param_name not in case.omitted_params

    def test_generate_multiple_omissions(self):
        """测试生成多个字段同时缺失的用例"""
        cases = self.strategy.generate_multiple_omissions(
            params=self.sample_params,
            required_fields=self.required_fields,
            omit_count=2
        )
        # C(3,2) = 3 个组合
        assert len(cases) == 3

        # 验证每个 case 的 omitted_params 不包含被省略的字段
        for case in cases:
            omitted_fields = case.param_name.split(', ')
            for field in omitted_fields:
                assert field not in case.omitted_params

    def test_generate_all_omitted(self):
        """测试生成所有必填字段全部缺失的用例"""
        case = self.strategy.generate_all_omitted(
            params=self.sample_params,
            required_fields=self.required_fields
        )
        assert case.param_name == 'ALL_REQUIRED'
        assert case.category == 'required_field_all'
        # omitted_params 应该只包含非必填字段
        assert 'patient_id' not in case.omitted_params
        assert 'name' not in case.omitted_params
        assert 'department' not in case.omitted_params

    def test_validate_response_correct_error(self):
        """测试验证正确返回错误码"""
        result = self.strategy.validate_response(
            status_code=400,
            response_body={'error': '缺少必填字段'},
            expected_error_codes=[400, 422]
        )
        assert result is True

    def test_validate_response_wrong_code(self):
        """测试验证错误的状态码"""
        result = self.strategy.validate_response(
            status_code=200,
            response_body={'error': '缺少必填字段'},
            expected_error_codes=[400, 422]
        )
        assert result is False

    def test_extract_error_message_dict(self):
        """测试从字典响应中提取错误信息"""
        response = {'error': 'patient_id is required', 'code': 400}
        msg = self.strategy.extract_error_message(response)
        assert msg == 'patient_id is required'

    def test_extract_error_message_string(self):
        """测试从字符串响应中提取错误信息"""
        response = 'patient_id is required'
        msg = self.strategy.extract_error_message(response)
        assert msg == 'patient_id is required'

    def test_extract_error_message_bytes(self):
        """测试从字节响应中提取错误信息"""
        response = b'patient_id is required'
        msg = self.strategy.extract_error_message(response)
        assert msg == 'patient_id is required'

    def test_extract_error_message_nested(self):
        """测试从嵌套字典中提取错误信息"""
        response = {'detail': [{'loc': ['body', 'patient_id'], 'msg': 'field required'}]}
        msg = self.strategy.extract_error_message(response)
        assert 'field required' in msg

    def test_generate_no_required_fields(self):
        """测试没有必填字段的情况"""
        cases = self.strategy.generate(
            param_name='any',
            params={'optional': 'value'},
            required_fields=[]
        )
        assert len(cases) == 0

    def test_generate_field_not_in_params(self):
        """测试必填字段不在参数中的情况"""
        cases = self.strategy.generate(
            param_name='missing_field',
            params={'other': 'value'},
            required_fields=['missing_field']
        )
        # missing_field 不在 params 中，所以不会生成用例
        assert len(cases) == 0

    def test_multiple_omissions_empty_params(self):
        """测试空参数字典"""
        cases = self.strategy.generate_all_combinations(
            params={},
            required_fields=['field1', 'field2']
        )
        assert len(cases) == 0

    def test_empty_required_fields_list(self):
        """测试空必填字段列表"""
        case = self.strategy.generate_all_omitted(
            params={'optional': 'value'},
            required_fields=[]
        )
        # 所有字段都不是必填，所以 omitted_params 等于原始 params
        assert case.param_name == 'ALL_REQUIRED'
        assert 'optional' in case.omitted_params


class TestEdgeCases:
    """边界情况测试"""

    def setup_method(self):
        self.strategy = RequiredFieldTestStrategy()

    def test_special_characters_in_field_names(self):
        """测试字段名包含特殊字符"""
        params = {'patient.name': '张三', 'patient#id': 'P12345'}
        required_fields = ['patient.name']

        cases = self.strategy.generate_all_combinations(
            params=params,
            required_fields=required_fields
        )
        assert len(cases) == 1

    def test_chinese_field_names(self):
        """测试中文字段名"""
        params = {'患者编号': 'P12345', '患者姓名': '张三'}
        required_fields = ['患者编号']

        cases = self.strategy.generate_all_combinations(
            params=params,
            required_fields=required_fields
        )
        assert len(cases) == 1
        assert cases[0].param_name == '患者编号'
        assert '患者编号' not in cases[0].omitted_params

    def test_unicode_in_params(self):
        """测试参数值包含 Unicode"""
        params = {'name': '张三', 'id': 'P12345'}
        required_fields = ['name', 'id']

        cases = self.strategy.generate_all_combinations(
            params=params,
            required_fields=required_fields
        )
        assert len(cases) == 2

    def test_large_number_of_required_fields(self):
        """测试大量必填字段"""
        params = {f'field{i}': f'value{i}' for i in range(20)}
        required_fields = [f'field{i}' for i in range(20)]

        cases = self.strategy.generate_all_combinations(
            params=params,
            required_fields=required_fields
        )
        assert len(cases) == 20

    def test_multiple_omissions_with_large_fields(self):
        """测试大量字段同时缺失"""
        params = {f'field{i}': f'value{i}' for i in range(10)}
        required_fields = [f'field{i}' for i in range(10)]

        cases = self.strategy.generate_multiple_omissions(
            params=params,
            required_fields=required_fields,
            omit_count=3
        )
        # C(10,3) = 120
        assert len(cases) == 120


if __name__ == '__main__':
    pytest.main([__file__, '-v'])