"""
格式校验测试模块
测试日期、邮箱、手机号、身份证等格式字段的错误格式输入，验证校验逻辑
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass


@dataclass
class FormatTestCase:
    """格式错误测试用例"""
    name: str
    param_name: str
    value: Any
    format_type: str  # date, datetime, email, phone, id_card, json, custom
    description: str
    category: str = "format_error"

    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'param_name': self.param_name,
            'value': self.value,
            'format_type': self.format_type,
            'description': self.description,
            'category': self.category
        }


class FormatTestStrategy:
    """格式错误测试策略"""

    # 日期格式（YYYY-MM-DD）的错误变体
    DATE_INVALID_FORMATS = [
        ("2026/05/06", "斜杠分隔"),
        ("2026.05.06", "点分隔"),
        ("06-05-2026", "日月年"),
        ("05-06-2026", "月日年"),
        ("20260506", "无分隔"),
        ("2026-5-6", "月份为单数"),
        ("26-05-06", "两位年份"),
        ("2026-13-01", "无效月份"),
        ("2026-02-30", "无效日期"),
        ("2026/13/01", "斜杠+无效月份"),
        ("2026-00-01", "零月份"),
        ("2026-01-00", "零日期"),
        ("abcd-05-06", "非数字年份"),
        ("2026-05-6a", "日期含字母"),
        ("2026-5-06", "月份缺前导零"),
        ("2026-05-06 ", "日期后有空格"),
        (" 2026-05-06", "日期前有空格"),
    ]

    # 时间格式（HH:MM:SS）的错误变体
    TIME_INVALID_FORMATS = [
        ("25:00:00", "小时超过23"),
        ("12:60:00", "分钟超过59"),
        ("12:00:60", "秒数超过59"),
        ("12:0:00", "分钟为单数"),
        ("12:00:0", "秒为单数"),
        ("12-00-00", "横杠分隔"),
        ("120000", "无分隔"),
        ("12:00", "缺少秒"),
        ("12:0", "缺少秒且为单数"),
        ("ab:00:00", "小时含字母"),
        ("12:cd:00", "分钟含字母"),
    ]

    # 日期时间组合的错误格式
    DATETIME_INVALID_FORMATS = [
        ("2026/05/06 12:00:00", "斜杠日期+空格+冒号时间"),
        ("2026.05.06 12-00-00", "点日期+短横时间"),
        ("2026-05-06T12:00:00", "ISO格式但时区错误"),
        ("2026-05-06 12:00", "缺少秒"),
        ("2026-5-6 12:00:00", "月份日期为单数"),
        ("2026/05/06T12:00:00", "混合格式"),
    ]

    # 手机号错误格式
    PHONE_INVALID_FORMATS = [
        ("12345678901", "11位但非1开头"),
        ("1234567890", "10位"),
        ("123456789", "9位"),
        ("0123456789", "以0开头"),
        ("+11234567890", "带国家码"),
        ("12345abcde", "含字母"),
        ("123-456-7890", "含横杠"),
        ("123 456 7890", "含空格"),
        ("(123)456-7890", "括号格式"),
        ("012-3456-7890", "带前导0和横杠"),
    ]

    # 身份证号错误格式（18位）
    ID_CARD_INVALID_FORMATS = [
        ("123456789012345678", "全数字"),
        ("12345678901234567X", "17位+X"),
        ("12345678901234567x", "17位+x"),
        ("X23456789012345678", "以X开头"),
        ("12345678901234567Y", "最后为Y"),
        ("123456789012345670", "校验位错误"),
        ("12345678901234567", "17位"),
        ("12345678901234", "14位"),
        ("1234567890123456789", "19位"),
    ]

    # 邮箱错误格式
    EMAIL_INVALID_FORMATS = [
        ("not an email", "纯文本"),
        ("@example.com", "缺少用户名"),
        ("user@", "缺少域名"),
        ("user@example", "缺少后缀"),
        ("user@.com", "点开头"),
        ("user@example.", "末尾有点"),
        ("user..user@example.com", "双点"),
        ("user@example..com", "域名双点"),
        ("user @example.com", "含空格"),
        ("user@example.com.", "末尾多余点"),
        ("user\t@example.com", "含Tab"),
        ("user\n@example.com", "含换行"),
    ]

    # JSON 错误格式
    JSON_INVALID_FORMATS = [
        ('{"key": "value"', "缺少闭合括号"),
        ('{"key": value}', "值缺引号"),
        ('{"key": "value",}', "末尾逗号"),
        ('{"key": "v', "字符串未闭合"),
        ('{key: "value"}', "键缺引号"),
        ('{"key":}', "值为空"),
        ("{'key': 'value'}", "单引号"),
        ('{"key": "va"lue"}', "字符串内含引号"),
        ("null", "仅为null"),
        ("[1, 2,]", "数组末尾逗号"),
    ]

    # 年龄格式错误（针对 integer 类型但非数字的输入）
    AGE_INVALID_FORMATS = [
        ("abc", "字母"),
        ("12.5", "浮点数"),
        ("-5", "负数"),
        ("0", "零（对于需要正数的场景）"),
        ("150", "超出范围"),
        ("", "空字符串"),
        (" ", "空格"),
    ]

    def generate_date_tests(self, param_name: str) -> List[FormatTestCase]:
        """生成日期格式错误测试用例"""
        cases = []
        for value, desc in self.DATE_INVALID_FORMATS:
            cases.append(FormatTestCase(
                name=f"{param_name}: 日期格式错误 - {desc}",
                param_name=param_name,
                value=value,
                format_type='date',
                description=desc,
                category='format_error'
            ))
        return cases

    def generate_time_tests(self, param_name: str) -> List[FormatTestCase]:
        """生成时间格式错误测试用例"""
        cases = []
        for value, desc in self.TIME_INVALID_FORMATS:
            cases.append(FormatTestCase(
                name=f"{param_name}: 时间格式错误 - {desc}",
                param_name=param_name,
                value=value,
                format_type='time',
                description=desc,
                category='format_error'
            ))
        return cases

    def generate_datetime_tests(self, param_name: str) -> List[FormatTestCase]:
        """生成日期时间格式错误测试用例"""
        cases = []
        for value, desc in self.DATETIME_INVALID_FORMATS:
            cases.append(FormatTestCase(
                name=f"{param_name}: 日期时间格式错误 - {desc}",
                param_name=param_name,
                value=value,
                format_type='datetime',
                description=desc,
                category='format_error'
            ))
        return cases

    def generate_phone_tests(self, param_name: str) -> List[FormatTestCase]:
        """生成手机号格式错误测试用例"""
        cases = []
        for value, desc in self.PHONE_INVALID_FORMATS:
            cases.append(FormatTestCase(
                name=f"{param_name}: 手机号格式错误 - {desc}",
                param_name=param_name,
                value=value,
                format_type='phone',
                description=desc,
                category='format_error'
            ))
        return cases

    def generate_id_card_tests(self, param_name: str) -> List[FormatTestCase]:
        """生成身份证号格式错误测试用例"""
        cases = []
        for value, desc in self.ID_CARD_INVALID_FORMATS:
            cases.append(FormatTestCase(
                name=f"{param_name}: 身份证号格式错误 - {desc}",
                param_name=param_name,
                value=value,
                format_type='id_card',
                description=desc,
                category='format_error'
            ))
        return cases

    def generate_email_tests(self, param_name: str) -> List[FormatTestCase]:
        """生成邮箱格式错误测试用例"""
        cases = []
        for value, desc in self.EMAIL_INVALID_FORMATS:
            cases.append(FormatTestCase(
                name=f"{param_name}: 邮箱格式错误 - {desc}",
                param_name=param_name,
                value=value,
                format_type='email',
                description=desc,
                category='format_error'
            ))
        return cases

    def generate_json_tests(self, param_name: str) -> List[FormatTestCase]:
        """生成 JSON 格式错误测试用例"""
        cases = []
        for value, desc in self.JSON_INVALID_FORMATS:
            cases.append(FormatTestCase(
                name=f"{param_name}: JSON格式错误 - {desc}",
                param_name=param_name,
                value=value,
                format_type='json',
                description=desc,
                category='format_error'
            ))
        return cases

    def generate_age_tests(self, param_name: str) -> List[FormatTestCase]:
        """生成年龄格式错误测试用例（针对 integer 类型）"""
        cases = []
        for value, desc in self.AGE_INVALID_FORMATS:
            cases.append(FormatTestCase(
                name=f"{param_name}: 年龄格式错误 - {desc}",
                param_name=param_name,
                value=value,
                format_type='integer',
                description=desc,
                category='format_error'
            ))
        return cases

    def generate_by_pattern(self, param_name: str, pattern: str) -> List[FormatTestCase]:
        """根据正则表达式 pattern 生成对应的格式错误测试用例

        Args:
            param_name: 参数名
            pattern: 正则表达式模式

        Returns:
            格式错误测试用例列表
        """
        cases = []

        # 根据常见 pattern 映射到对应的测试集
        if 'date' in pattern.lower() or 'YYYY-MM-DD' in pattern:
            return self.generate_date_tests(param_name)
        elif 'time' in pattern.lower() or 'HH:MM:SS' in pattern:
            return self.generate_time_tests(param_name)
        elif 'datetime' in pattern.lower():
            return self.generate_datetime_tests(param_name)
        elif 'phone' in pattern.lower() or '1[3-9]' in pattern:
            return self.generate_phone_tests(param_name)
        elif 'id' in pattern.lower() or 'card' in pattern.lower() or '[0-9]{17}' in pattern:
            return self.generate_id_card_tests(param_name)
        elif 'email' in pattern.lower():
            return self.generate_email_tests(param_name)

        return cases

    def generate_custom_tests(self, param_name: str, format_type: str,
                             invalid_values: List[Any]) -> List[FormatTestCase]:
        """生成自定义格式的测试用例

        Args:
            param_name: 参数名
            format_type: 格式类型描述
            invalid_values: 无效值列表

        Returns:
            格式错误测试用例列表
        """
        cases = []
        for i, value in enumerate(invalid_values):
            cases.append(FormatTestCase(
                name=f"{param_name}: {format_type} 测试 #{i+1}",
                param_name=param_name,
                value=value,
                format_type=format_type,
                description=f"自定义格式测试 #{i+1}",
                category='format_error'
            ))
        return cases

    def generate_all_format_tests(self, param_name: str, param_type: str,
                                  pattern: Optional[str] = None) -> List[FormatTestCase]:
        """根据参数类型和 pattern 生成所有适用的格式错误测试用例

        Args:
            param_name: 参数名
            param_type: 参数类型（string, number, integer 等）
            pattern: 正则表达式模式（可选）

        Returns:
            所有适用的格式错误测试用例
        """
        cases = []

        if pattern:
            pattern_cases = self.generate_by_pattern(param_name, pattern)
            cases.extend(pattern_cases)
        else:
            # 如果没有 pattern，根据 param_type 推断
            if param_type == 'string':
                # 对 string 类型，生成多种格式的测试
                cases.extend(self.generate_date_tests(param_name))
                cases.extend(self.generate_phone_tests(param_name))
                cases.extend(self.generate_email_tests(param_name))
            elif param_type in ('number', 'integer', 'int'):
                cases.extend(self.generate_age_tests(param_name))

        return cases