"""
参数类型边界测试模块
对 number/integer 类型参数进行边界值测试，对 string 类型进行长度边界测试
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass


@dataclass
class BoundaryTestCase:
    """边界测试用例"""
    name: str
    param_name: str
    value: Any
    description: str
    category: str  # number_boundary, string_boundary

    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'param_name': self.param_name,
            'value': self.value,
            'description': self.description,
            'category': self.category
        }


class NumberBoundaryTestStrategy:
    """数字边界值测试策略"""

    # 系统极限常量
    INT_MAX = 2147483647
    INT_MIN = -2147483648
    LONG_MAX = 9223372036854775807
    LONG_MIN = -9223372036854775808
    DOUBLE_MAX = 1.7976931348623157e+308
    DOUBLE_MIN = -1.7976931348623157e+308

    def generate(self, param_name: str, param_min: Optional[float] = None,
                param_max: Optional[float] = None) -> List[BoundaryTestCase]:
        """生成数字边界测试用例

        Args:
            param_name: 参数名
            param_min: 参数最小值（可选）
            param_max: 参数最大值（可选）

        Returns:
            边界测试用例列表
        """
        cases = []

        # 基本边界值
        basic_cases = [
            (-1, '负数'),
            (0, '零'),
            (1, '一'),
            (0.5, '浮点数 0.5'),
            (-0.5, '负浮点数 -0.5'),
        ]
        for value, desc in basic_cases:
            cases.append(BoundaryTestCase(
                name=f"{param_name}: {desc}",
                param_name=param_name,
                value=value,
                description=desc,
                category='number_boundary'
            ))

        # 契约定义的边界值
        if param_min is not None:
            cases.append(BoundaryTestCase(
                name=f"{param_name}: 小于最小值 {param_min}",
                param_name=param_name,
                value=param_min - 1,
                description=f'值 {param_min - 1} 小于最小值 {param_min}',
                category='number_boundary'
            ))
            cases.append(BoundaryTestCase(
                name=f"{param_name}: 最小值 {param_min}",
                param_name=param_name,
                value=param_min,
                description=f'最小值 {param_min}',
                category='number_boundary'
            ))

        if param_max is not None:
            cases.append(BoundaryTestCase(
                name=f"{param_name}: 最大值 {param_max}",
                param_name=param_name,
                value=param_max,
                description=f'最大值 {param_max}',
                category='number_boundary'
            ))
            cases.append(BoundaryTestCase(
                name=f"{param_name}: 大于最大值 {param_max}",
                param_name=param_name,
                value=param_max + 1,
                description=f'值 {param_max + 1} 大于最大值 {param_max}',
                category='number_boundary'
            ))

        # 系统极限值
        limit_cases = [
            (self.INT_MAX, 'INT_MAX (2147483647)'),
            (self.INT_MIN, 'INT_MIN (-2147483648)'),
            (self.LONG_MAX, 'LONG_MAX'),
            (self.LONG_MIN, 'LONG_MIN'),
            (self.DOUBLE_MAX, 'DOUBLE_MAX'),
            (self.DOUBLE_MIN, 'DOUBLE_MIN'),
        ]
        for value, desc in limit_cases:
            cases.append(BoundaryTestCase(
                name=f"{param_name}: {desc}",
                param_name=param_name,
                value=value,
                description=desc,
                category='number_boundary'
            ))

        # 科学计数法与特殊值
        scientific_cases = [
            (1e-10, '科学计数法 1e-10'),
            (1e10, '科学计数法 1e10'),
            (1.5e-10, '科学计数法 1.5e-10'),
            (float('inf'), '正无穷'),
            (float('-inf'), '负无穷'),
            (float('nan'), 'NaN'),
        ]
        for value, desc in scientific_cases:
            cases.append(BoundaryTestCase(
                name=f"{param_name}: {desc}",
                param_name=param_name,
                value=value,
                description=desc,
                category='number_boundary'
            ))

        # 极小和极大浮点数
        tiny_cases = [
            (1e-100, '极小浮点数 1e-100'),
            (1e100, '极大浮点数 1e100'),
        ]
        for value, desc in tiny_cases:
            cases.append(BoundaryTestCase(
                name=f"{param_name}: {desc}",
                param_name=param_name,
                value=value,
                description=desc,
                category='number_boundary'
            ))

        return cases

    def generate_integer_only(self, param_name: str, param_min: Optional[int] = None,
                              param_max: Optional[int] = None) -> List[BoundaryTestCase]:
        """仅生成整数边界测试用例（不包含浮点特殊值）"""
        cases = []

        basic_cases = [
            (-1, '负一'),
            (0, '零'),
            (1, '正一'),
        ]
        for value, desc in basic_cases:
            cases.append(BoundaryTestCase(
                name=f"{param_name}: {desc}",
                param_name=param_name,
                value=value,
                description=desc,
                category='number_boundary'
            ))

        if param_min is not None:
            cases.append(BoundaryTestCase(
                name=f"{param_name}: 小于最小值 {param_min}",
                param_name=param_name,
                value=param_min - 1,
                description=f'小于最小值 {param_min}',
                category='number_boundary'
            ))
            cases.append(BoundaryTestCase(
                name=f"{param_name}: 最小值 {param_min}",
                param_name=param_name,
                value=param_min,
                description=f'最小值 {param_min}',
                category='number_boundary'
            ))

        if param_max is not None:
            cases.append(BoundaryTestCase(
                name=f"{param_name}: 最大值 {param_max}",
                param_name=param_name,
                value=param_max,
                description=f'最大值 {param_max}',
                category='number_boundary'
            ))
            cases.append(BoundaryTestCase(
                name=f"{param_name}: 大于最大值 {param_max}",
                param_name=param_name,
                value=param_max + 1,
                description=f'大于最大值 {param_max}',
                category='number_boundary'
            ))

        # 整数极限
        cases.append(BoundaryTestCase(
            name=f"{param_name}: INT_MAX",
            param_name=param_name,
            value=self.INT_MAX,
            description='INT_MAX',
            category='number_boundary'
        ))
        cases.append(BoundaryTestCase(
            name=f"{param_name}: INT_MIN",
            param_name=param_name,
            value=self.INT_MIN,
            description='INT_MIN',
            category='number_boundary'
        ))

        return cases


class StringBoundaryTestStrategy:
    """字符串边界值测试策略"""

    def generate(self, param_name: str, min_length: Optional[int] = None,
                max_length: Optional[int] = None) -> List[BoundaryTestCase]:
        """生成字符串边界测试用例

        Args:
            param_name: 参数名
            min_length: 最小长度（可选）
            max_length: 最大长度（可选）

        Returns:
            边界测试用例列表
        """
        cases = []

        # 空与短字符串
        empty_cases = [
            ('', '空字符串'),
            ('A', '单字符'),
            ('中', '中文单字符'),
            ('　', '全角空格'),
            ('   ', '多个空格'),
            ('a b', '含空格'),
        ]
        for value, desc in empty_cases:
            cases.append(BoundaryTestCase(
                name=f"{param_name}: {desc}",
                param_name=param_name,
                value=value,
                description=desc,
                category='string_boundary'
            ))

        # 转义与特殊字符
        special_cases = [
            ('\n\t\r', '转义字符'),
            ('\x00\xFF', '二进制字符'),
            ('\'', '单引号'),
            ('"', '双引号'),
            ('\\', '反斜杠'),
            ('\b', '退格符'),
            ('\0', '空字符'),
        ]
        for value, desc in special_cases:
            cases.append(BoundaryTestCase(
                name=f"{param_name}: {desc}",
                param_name=param_name,
                value=value,
                description=desc,
                category='string_boundary'
            ))

        # 契约长度边界
        if max_length is not None and max_length > 0:
            cases.append(BoundaryTestCase(
                name=f"{param_name}: 长度等于 max_length ({max_length})",
                param_name=param_name,
                value='A' * max_length,
                description=f'长度 {max_length}',
                category='string_boundary'
            ))
            cases.append(BoundaryTestCase(
                name=f"{param_name}: 长度 max_length + 1 ({max_length + 1})",
                param_name=param_name,
                value='A' * (max_length + 1),
                description=f'长度 {max_length + 1} 超过限制 {max_length}',
                category='string_boundary'
            ))

        if min_length is not None and min_length > 1:
            cases.append(BoundaryTestCase(
                name=f"{param_name}: 长度 min_length - 1 ({min_length - 1})",
                param_name=param_name,
                value='A' * (min_length - 1),
                description=f'长度 {min_length - 1} 低于最小值 {min_length}',
                category='string_boundary'
            ))

        # 超长字符串
        overflow_cases = [
            ('A' * 1000, '超长 1000'),
            ('A' * 10000, '超长 10000'),
            ('A' * 100000, '超长 100000'),
        ]
        for value, desc in overflow_cases:
            cases.append(BoundaryTestCase(
                name=f"{param_name}: {desc}",
                param_name=param_name,
                value=value,
                description=desc,
                category='string_boundary'
            ))

        # Unicode 超长
        unicode_cases = [
            ('中' * 100, '中文超长 100'),
            ('中' * 1000, '中文超长 1000'),
            ('𝕳𝖊𝖑𝖑𝖔', '特殊 Unicode'),
            ('𝕳' * 1000, '特殊 Unicode 超长'),
            ('😀' * 100, 'Emoji 超长 100'),
            ('😀' * 1000, 'Emoji 超长 1000'),
            ('한' * 100, '韩文超长'),
            ('あ' * 100, '日文超长'),
        ]
        for value, desc in unicode_cases:
            cases.append(BoundaryTestCase(
                name=f"{param_name}: {desc}",
                param_name=param_name,
                value=value,
                description=desc,
                category='string_boundary'
            ))

        return cases


class TypeBoundaryTester:
    """类型边界测试执行器（整合 number 和 string）"""

    def __init__(self):
        self.number_strategy = NumberBoundaryTestStrategy()
        self.string_strategy = StringBoundaryTestStrategy()

    def generate_number_tests(self, param_name: str, param_min: Optional[float] = None,
                             param_max: Optional[float] = None) -> List[BoundaryTestCase]:
        """生成数字类型边界测试用例"""
        return self.number_strategy.generate(param_name, param_min, param_max)

    def generate_string_tests(self, param_name: str, min_length: Optional[int] = None,
                             max_length: Optional[int] = None) -> List[BoundaryTestCase]:
        """生成字符串类型边界测试用例"""
        return self.string_strategy.generate(param_name, min_length, max_length)

    def generate_for_param(self, param_name: str, param_type: str,
                          param_min: Optional[float] = None,
                          param_max: Optional[float] = None,
                          min_length: Optional[int] = None,
                          max_length: Optional[int] = None) -> List[BoundaryTestCase]:
        """根据参数类型生成对应的边界测试用例"""
        if param_type in ('number', 'integer', 'int', 'float', 'double'):
            return self.generate_number_tests(param_name, param_min, param_max)
        elif param_type in ('string', 'str'):
            return self.generate_string_tests(param_name, min_length, max_length)
        return []