"""
必填参数缺失测试模块
测试每个必填参数缺失时的接口响应，验证是否有恰当的错误提示
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass


@dataclass
class MissingFieldTestCase:
    """缺失必填参数测试用例"""
    param_name: str
    omitted_params: List[str]
    original_params: Dict[str, Any]
    description: str
    category: str = "required_field"

    def to_dict(self) -> Dict[str, Any]:
        return {
            'param_name': self.param_name,
            'omitted_params': self.omitted_params,
            'original_params': self.original_params,
            'description': self.description,
            'category': self.category
        }


class RequiredFieldTestStrategy:
    """必填参数缺失测试策略"""

    def generate(self, param_name: str, params: Dict[str, Any],
                required_fields: List[str]) -> List[MissingFieldTestCase]:
        """
        生成必填参数缺失测试用例

        Args:
            param_name: 被测试的参数名（选其中之一缺失）
            params: 完整参数字典
            required_fields: 必填字段列表

        Returns:
            缺失测试用例列表
        """
        cases = []

        # 测试每个必填字段缺失的情况
        for field in required_fields:
            if field in params:
                # 创建省略该字段的参数副本
                omitted_params = {k: v for k, v in params.items() if k != field}
                cases.append(MissingFieldTestCase(
                    param_name=field,
                    omitted_params=list(omitted_params.keys()),
                    original_params=params,
                    description=f'缺失必填字段 {field}',
                    category='required_field'
                ))

        return cases

    def generate_all_combinations(self, params: Dict[str, Any],
                                  required_fields: List[str]) -> List[MissingFieldTestCase]:
        """
        生成所有必填字段缺失的测试用例（每个必填字段单独缺失）

        Args:
            params: 完整参数字典
            required_fields: 必填字段列表

        Returns:
            所有必填字段缺失的测试用例列表
        """
        cases = []

        for field in required_fields:
            if field in params:
                # 创建省略该字段的参数副本
                omitted_params = {k: v for k, v in params.items() if k != field}
                cases.append(MissingFieldTestCase(
                    param_name=field,
                    omitted_params=list(omitted_params.keys()),
                    original_params=params,
                    description=f'缺失必填字段 {field}',
                    category='required_field'
                ))

        return cases

    def generate_multiple_omissions(self, params: Dict[str, Any],
                                    required_fields: List[str],
                                    omit_count: int = 2) -> List[MissingFieldTestCase]:
        """
        生成多个必填字段同时缺失的测试用例

        Args:
            params: 完整参数字典
            required_fields: 必填字段列表
            omit_count: 同时缺失的字段数量

        Returns:
            多字段缺失测试用例列表
        """
        from itertools import combinations

        cases = []

        # 生成所有 omit_count 字段的组合
        for fields_to_omit in combinations(required_fields, omit_count):
            if all(f in params for f in fields_to_omit):
                omitted_params = {k: v for k, v in params.items()
                                  if k not in fields_to_omit}
                cases.append(MissingFieldTestCase(
                    param_name=', '.join(fields_to_omit),
                    omitted_params=list(omitted_params.keys()),
                    original_params=params,
                    description=f'缺失必填字段组 {", ".join(fields_to_omit)}',
                    category='required_field_multiple'
                ))

        return cases

    def generate_all_omitted(self, params: Dict[str, Any],
                            required_fields: List[str]) -> MissingFieldTestCase:
        """
        生成所有必填字段全部缺失的测试用例

        Args:
            params: 完整参数字典
            required_fields: 必填字段列表

        Returns:
            空请求测试用例
        """
        omitted_params = {k: v for k, v in params.items()
                         if k not in required_fields}
        return MissingFieldTestCase(
            param_name='ALL_REQUIRED',
            omitted_params=list(omitted_params.keys()),
            original_params=params,
            description='所有必填字段均缺失',
            category='required_field_all'
        )

    def validate_response(self, status_code: int, response_body: Any,
                         expected_error_codes: List[int]) -> bool:
        """
        验证响应是否正确处理了必填字段缺失

        Args:
            status_code: 响应状态码
            response_body: 响应体
            expected_error_codes: 期望的错误码列表（如 400, 422）

        Returns:
            是否正确返回了错误
        """
        if status_code in expected_error_codes:
            return True
        return False

    def extract_error_message(self, response_body: Any) -> Optional[str]:
        """
        从响应体中提取错误信息

        Args:
            response_body: 响应体（可能是 dict, str, 或 bytes）

        Returns:
            错误信息字符串
        """
        if isinstance(response_body, dict):
            # 尝试常见错误信息字段
            for key in ['error', 'message', 'msg', 'detail', 'details', 'error_message']:
                if key in response_body:
                    return str(response_body[key])
            # 返回整个字典的字符串形式
            return str(response_body)
        elif isinstance(response_body, str):
            return response_body
        elif isinstance(response_body, bytes):
            return response_body.decode('utf-8', errors='ignore')
        return None