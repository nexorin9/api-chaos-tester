"""
边界测试用例生成器
基于契约定义和校验规则，自动生成边界测试用例
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import re


@dataclass
class TestCase:
    """测试用例"""
    name: str
    endpoint_path: str
    method: str
    params: Dict[str, Any]
    case_type: str  # empty, overflow, type_error, format_error, sql_injection, xss
    description: str = ""

    def to_dict(self) -> Dict:
        return {
            'name': self.name,
            'endpoint': self.endpoint_path,
            'method': self.method,
            'params': self.params,
            'case_type': self.case_type,
            'description': self.description
        }


class TestCaseGenerator:
    """测试用例生成器"""

    def __init__(self, contract):
        self.contract = contract

    def generate_all(self) -> List[TestCase]:
        """为所有端点生成测试用例"""
        test_cases = []
        for endpoint in self.contract.endpoints:
            test_cases.extend(self.generate_for_endpoint(endpoint))
        return test_cases

    def generate_for_endpoint(self, endpoint) -> List[TestCase]:
        """为单个端点生成测试用例"""
        test_cases = []
        test_cases.extend(self._generate_empty_tests(endpoint))
        test_cases.extend(self._generate_overflow_tests(endpoint))
        test_cases.extend(self._generate_type_error_tests(endpoint))
        test_cases.extend(self._generate_format_error_tests(endpoint))
        test_cases.extend(self._generate_sql_injection_tests(endpoint))
        test_cases.extend(self._generate_xss_tests(endpoint))
        return test_cases

    def _generate_empty_tests(self, endpoint) -> List[TestCase]:
        """生成空值测试用例"""
        test_cases = []
        for param in endpoint.parameters:
            if param.required:
                test_cases.append(TestCase(
                    name=f"[空值] {param.name} 必填参数空值",
                    endpoint_path=endpoint.path,
                    method=endpoint.method,
                    params={param.name: ""},
                    case_type="empty",
                    description=f"必填参数 {param.name} 传入空字符串"
                ))
                test_cases.append(TestCase(
                    name=f"[空值] {param.name} 必填参数 None",
                    endpoint_path=endpoint.path,
                    method=endpoint.method,
                    params={param.name: None},
                    case_type="empty",
                    description=f"必填参数 {param.name} 传入 None"
                ))
        return test_cases

    def _generate_overflow_tests(self, endpoint) -> List[TestCase]:
        """生成超长/溢出测试用例"""
        test_cases = []
        for param in endpoint.parameters:
            if param.param_type in ('string', 'str'):
                max_len = param.validation.max_length
                if max_len:
                    # 超长字符串
                    overflow_value = "A" * (max_len + 100)
                    test_cases.append(TestCase(
                        name=f"[超长] {param.name} 超出最大长度 {max_len}",
                        endpoint_path=endpoint.path,
                        method=endpoint.method,
                        params={param.name: overflow_value},
                        case_type="overflow",
                        description=f"字符串长度 {max_len + 100} 超过限制 {max_len}"
                    ))
                else:
                    # 无限制时的默认超长
                    overflow_value = "A" * 10000
                    test_cases.append(TestCase(
                        name=f"[超长] {param.name} 默认超长字符串",
                        endpoint_path=endpoint.path,
                        method=endpoint.method,
                        params={param.name: overflow_value},
                        case_type="overflow",
                        description=f"字符串长度 10000"
                    ))
            elif param.param_type in ('number', 'integer', 'int'):
                min_val = param.validation.minimum
                max_val = param.validation.maximum
                # 超大数值
                test_cases.append(TestCase(
                    name=f"[溢出] {param.name} 超大数值",
                    endpoint_path=endpoint.path,
                    method=endpoint.method,
                    params={param.name: 999999999999999},
                    case_type="overflow",
                    description="超出整数范围"
                ))
                # 超小数值
                test_cases.append(TestCase(
                    name=f"[溢出] {param.name} 超小数值",
                    endpoint_path=endpoint.path,
                    method=endpoint.method,
                    params={param.name: -999999999999999},
                    case_type="overflow",
                    description="超出整数范围"
                ))
                # 超出范围
                if min_val is not None:
                    test_cases.append(TestCase(
                        name=f"[越界] {param.name} 小于最小值 {min_val}",
                        endpoint_path=endpoint.path,
                        method=endpoint.method,
                        params={param.name: min_val - 1},
                        case_type="overflow",
                        description=f"值 {min_val - 1} 小于最小值 {min_val}"
                    ))
                if max_val is not None:
                    test_cases.append(TestCase(
                        name=f"[越界] {param.name} 大于最大值 {max_val}",
                        endpoint_path=endpoint.path,
                        method=endpoint.method,
                        params={param.name: max_val + 1},
                        case_type="overflow",
                        description=f"值 {max_val + 1} 大于最大值 {max_val}"
                    ))
        return test_cases

    def _generate_type_error_tests(self, endpoint) -> List[TestCase]:
        """生成类型错误测试用例"""
        test_cases = []
        for param in endpoint.parameters:
            if param.param_type == 'string':
                test_cases.append(TestCase(
                    name=f"[类型错误] {param.name} 传入数字",
                    endpoint_path=endpoint.path,
                    method=endpoint.method,
                    params={param.name: 12345},
                    case_type="type_error",
                    description="期望 string 类型，传入 number"
                ))
            elif param.param_type in ('number', 'integer', 'int'):
                test_cases.append(TestCase(
                    name=f"[类型错误] {param.name} 传入字符串",
                    endpoint_path=endpoint.path,
                    method=endpoint.method,
                    params={param.name: "not_a_number"},
                    case_type="type_error",
                    description="期望 number 类型，传入 string"
                ))
                test_cases.append(TestCase(
                    name=f"[类型错误] {param.name} 传入布尔",
                    endpoint_path=endpoint.path,
                    method=endpoint.method,
                    params={param.name: True},
                    case_type="type_error",
                    description="期望 number 类型，传入 boolean"
                ))
            elif param.param_type == 'boolean':
                test_cases.append(TestCase(
                    name=f"[类型错误] {param.name} 传入字符串",
                    endpoint_path=endpoint.path,
                    method=endpoint.method,
                    params={param.name: "true"},
                    case_type="type_error",
                    description="期望 boolean 类型，传入 string 'true'"
                ))
                test_cases.append(TestCase(
                    name=f"[类型错误] {param.name} 传入数字",
                    endpoint_path=endpoint.path,
                    method=endpoint.method,
                    params={param.name: 1},
                    case_type="type_error",
                    description="期望 boolean 类型，传入 number 1"
                ))
            elif param.param_type == 'array':
                test_cases.append(TestCase(
                    name=f"[类型错误] {param.name} 传入字符串",
                    endpoint_path=endpoint.path,
                    method=endpoint.method,
                    params={param.name: "not_an_array"},
                    case_type="type_error",
                    description="期望 array 类型，传入 string"
                ))
                test_cases.append(TestCase(
                    name=f"[类型错误] {param.name} 传入对象",
                    endpoint_path=endpoint.path,
                    method=endpoint.method,
                    params={param.name: {"key": "value"}},
                    case_type="type_error",
                    description="期望 array 类型，传入 object"
                ))
        return test_cases

    def _generate_format_error_tests(self, endpoint) -> List[TestCase]:
        """生成格式错误测试用例"""
        test_cases = []

        # 日期格式错误
        date_pattern_tests = [
            ("2026-13-01", "无效月份 13"),
            ("2026-02-30", "无效日期 30"),
            ("26-05-06", "短年份格式"),
            ("2026/05/06", "斜杠分隔符"),
            ("05-06-2026", "日月年顺序"),
            ("20260506", "无分隔符"),
            ("2026-5-6", "月份日期单位数"),
            ("invalid-date", "无效日期字符串"),
        ]

        for param in endpoint.parameters:
            if param.name in ('date', 'birth_date', 'admission_date', 'discharge_date',
                            'order_date', 'report_date', 'apply_date'):
                for date_value, desc in date_pattern_tests:
                    test_cases.append(TestCase(
                        name=f"[格式错误] {param.name} 日期格式 - {desc}",
                        endpoint_path=endpoint.path,
                        method=endpoint.method,
                        params={param.name: date_value},
                        case_type="format_error",
                        description=f"日期字段 {param.name} 传入错误格式: {date_value}"
                    ))

            # 时间格式错误
            if param.name in ('time', 'start_time', 'end_time', 'execute_time'):
                time_pattern_tests = [
                    ("25:00:00", "无效小时 25"),
                    ("12:60:00", "无效分钟 60"),
                    ("12:30:60", "无效秒 60"),
                    ("8:30:00", "单位数小时"),
                    ("8:30", "缺少秒"),
                    ("8", "仅小时"),
                    ("invalid-time", "无效时间字符串"),
                ]
                for time_value, desc in time_pattern_tests:
                    test_cases.append(TestCase(
                        name=f"[格式错误] {param.name} 时间格式 - {desc}",
                        endpoint_path=endpoint.path,
                        method=endpoint.method,
                        params={param.name: time_value},
                        case_type="format_error",
                        description=f"时间字段 {param.name} 传入错误格式: {time_value}"
                    ))

            # 手机号格式错误
            if param.name in ('phone', 'mobile', 'tel', 'telephone'):
                phone_tests = [
                    ("1234567890", "过短"),
                    ("12345678901234", "过长"),
                    ("123-4567-8901", "含连字符"),
                    ("(123) 456-7890", "含括号"),
                    ("abc-def-ghij", "字母"),
                    ("0123456789", "0 开头非手机"),
                ]
                for phone_value, desc in phone_tests:
                    test_cases.append(TestCase(
                        name=f"[格式错误] {param.name} 手机号格式 - {desc}",
                        endpoint_path=endpoint.path,
                        method=endpoint.method,
                        params={param.name: phone_value},
                        case_type="format_error",
                        description=f"手机号字段 {param.name} 传入错误格式: {phone_value}"
                    ))

            # 邮箱格式错误
            if param.name in ('email', 'mail', 'contact_email'):
                email_tests = [
                    ("not_an_email", "无 @"),
                    ("@hospital.com", "无用户名"),
                    ("user@", "无域名"),
                    ("user@hospital", "无 TLD"),
                    ("user hospital.com", "空格"),
                    ("user@hospital.c", "TLD 过短"),
                ]
                for email_value, desc in email_tests:
                    test_cases.append(TestCase(
                        name=f"[格式错误] {param.name} 邮箱格式 - {desc}",
                        endpoint_path=endpoint.path,
                        method=endpoint.method,
                        params={param.name: email_value},
                        case_type="format_error",
                        description=f"邮箱字段 {param.name} 传入错误格式: {email_value}"
                    ))

            # 身份证格式错误
            if param.name in ('id_card', 'id_number', 'identity', 'idno'):
                id_tests = [
                    ("123456789012345678", "18 位但无效"),
                    ("1234567890123456789", "19 位"),
                    ("12345678901234567X", "X 在错误位置"),
                    ("aaaaaaaaa", "全字母"),
                    ("123456789", "过短"),
                ]
                for id_value, desc in id_tests:
                    test_cases.append(TestCase(
                        name=f"[格式错误] {param.name} 身份证格式 - {desc}",
                        endpoint_path=endpoint.path,
                        method=endpoint.method,
                        params={param.name: id_value},
                        case_type="format_error",
                        description=f"身份证字段 {param.name} 传入错误格式: {id_value}"
                    ))

            # JSON 格式错误
            if param.name in ('json', 'data', 'payload', 'body'):
                json_tests = [
                    ('{"key": invalid}', "无效 JSON 值"),
                    ('{"key": }', "空值"),
                    ('{"key"', "不完整 JSON"),
                    ('key: value', "非 JSON 格式"),
                    ('[1, 2, 3', "不完整数组"),
                ]
                for json_value, desc in json_tests:
                    test_cases.append(TestCase(
                        name=f"[格式错误] {param.name} JSON格式 - {desc}",
                        endpoint_path=endpoint.path,
                        method=endpoint.method,
                        params={param.name: json_value},
                        case_type="format_error",
                        description=f"JSON 字段 {param.name} 传入错误格式: {json_value}"
                    ))

        return test_cases

    def _generate_sql_injection_tests(self, endpoint) -> List[TestCase]:
        """生成 SQL 注入测试用例"""
        test_cases = []
        sql_injection_patterns = [
            ("' OR '1'='1", "恒真条件"),
            ("' OR '1'='1' --", "恒真 + 注释"),
            ("' OR '1'='1' #", "恒真 + SQL 注释"),
            ("' OR '1'='1' /*", "恒真 + 块注释"),
            ("' OR 1=1 --", "数字恒真"),
            ("'; DROP TABLE users; --", "DROP 表"),
            ("'; DELETE FROM users; --", "DELETE 数据"),
            ("' UNION SELECT NULL, NULL, NULL --", "UNION 注入"),
            ("' UNION SELECT password, NULL, NULL FROM users --", "UNION 提取密码"),
            ("'; INSERT INTO users (name) VALUES ('hacker'); --", "INSERT 注入"),
            ("' OR 1=1 LIMIT 1 --", "限制结果"),
            ("' AND 1=2 --", "恒假条件"),
            ("admin' --", "绕过认证"),
            ("' OR 'a'='a", "简单恒真"),
            ("'; EXEC xp_cmdshell('dir'); --", "系统命令"),
            ("1' ORDER BY 100 --", "ORDER BY 探测"),
            ("1' UNION SELECT version() --", "版本探测"),
        ]

        for param in endpoint.parameters:
            if param.param_type in ('string', 'str'):
                for sql_value, desc in sql_injection_patterns:
                    test_cases.append(TestCase(
                        name=f"[SQL注入] {param.name} - {desc}",
                        endpoint_path=endpoint.path,
                        method=endpoint.method,
                        params={param.name: sql_value},
                        case_type="sql_injection",
                        description=f"字符串参数 {param.name} 尝试 SQL 注入: {sql_value[:30]}..."
                    ))
        return test_cases

    def _generate_xss_tests(self, endpoint) -> List[TestCase]:
        """生成 XSS 测试用例"""
        test_cases = []
        xss_patterns = [
            ("<script>alert('XSS')</script>", "script 标签"),
            ("<img src=x onerror=alert('XSS')>", "img onerror"),
            ("<svg onload=alert('XSS')>", "svg onload"),
            ("<iframe src=javascript:alert('XSS')>", "iframe"),
            ("javascript:alert('XSS')", "javascript 协议"),
            ("<body onload=alert('XSS')>", "body onload"),
            ("<input onfocus=alert('XSS') autofocus>", "input focus"),
            ("<select onfocus=alert('XSS') autofocus><option>", "select focus"),
            ("<textarea onfocus=alert('XSS') autofocus>", "textarea focus"),
            ("<keygen onfocus=alert('XSS') autofocus>", "keygen focus"),
            ("<video><source onerror=alert('XSS')>", "video source"),
            ("<audio src=x onerror=alert('XSS')>", "audio onerror"),
            ("<marquee onstart=alert('XSS')>", "marquee"),
            ("<object data='javascript:alert(\"XSS\")'>", "object"),
            ("<embed src='javascript:alert(\"XSS\")'>", "embed"),
            ("<a href='javascript:alert(\"XSS\")'>点击</a>", "a href"),
            ("<link rel='import' href='javascript:alert(\"XSS\")'>", "link import"),
            ("<base href='javascript:alert(\"XSS\")//'>", "base"),
            ("<meta http-equiv='refresh' content='0;url=javascript:alert(\"XSS\")'>", "meta refresh"),
            ("<div onclick='alert(\"XSS\")'>点击</div>", "div onclick"),
            ("<style>@import javascript:alert('XSS');</style>", "style import"),
            ("'><script>alert('XSS')</script>", "绕过引号"),
            ("<scr<script>ipt>alert('XSS')</scr</script>ipt>", "嵌套 script"),
            ("<img src='x' alt='\" onerror=alert(\"XSS\")'>", "img alt 属性"),
            ("alert(String.fromCharCode(88,83,83))", "字符编码"),
            ("<script>eval('alert(\"XSS\")')</script>", "eval 绕过"),
        ]

        for param in endpoint.parameters:
            if param.param_type in ('string', 'str'):
                for xss_value, desc in xss_patterns:
                    test_cases.append(TestCase(
                        name=f"[XSS] {param.name} - {desc}",
                        endpoint_path=endpoint.path,
                        method=endpoint.method,
                        params={param.name: xss_value},
                        case_type="xss",
                        description=f"字符串参数 {param.name} 尝试 XSS: {xss_value[:30]}..."
                    ))
        return test_cases


class SQLInjectionTestStrategy:
    """SQL 注入专项测试策略"""

    SQL_INJECTION_PATTERNS = [
        ("' OR '1'='1", "恒真条件"),
        ("' OR '1'='1' --", "恒真 + 注释"),
        ("' OR '1'='1' #", "恒真 + 哈希注释"),
        ("'; DROP TABLE users; --", "DROP 表"),
        ("'; DELETE FROM users; --", "DELETE 数据"),
        ("' UNION SELECT NULL, NULL, NULL --", "UNION 注入"),
        ("' UNION SELECT password, NULL, NULL FROM users --", "UNION 提取密码"),
        ("admin' --", "绕过认证"),
        ("1' ORDER BY 100 --", "ORDER BY 探测"),
        ("1' UNION SELECT version() --", "版本探测"),
    ]

    def generate(self, param_name: str, param_type: str) -> List[Dict[str, Any]]:
        """生成 SQL 注入测试用例"""
        if param_type not in ('string', 'str'):
            return []
        return [
            {'name': param_name, 'value': pattern, 'description': desc}
            for pattern, desc in self.SQL_INJECTION_PATTERNS
        ]


class XSSTestStrategy:
    """XSS 专项测试策略"""

    XSS_PATTERNS = [
        ("<script>alert('XSS')</script>", "script 标签"),
        ("<img src=x onerror=alert('XSS')>", "img onerror"),
        ("<svg onload=alert('XSS')>", "svg onload"),
        ("<iframe src=javascript:alert('XSS')>", "iframe"),
        ("javascript:alert('XSS')", "javascript 协议"),
        ("<div onclick='alert(\"XSS\")'>点击</div>", "div onclick"),
        ("'><script>alert('XSS')</script>", "绕过引号"),
        ("alert(String.fromCharCode(88,83,83))", "字符编码"),
    ]

    def generate(self, param_name: str, param_type: str) -> List[Dict[str, Any]]:
        """生成 XSS 测试用例"""
        if param_type not in ('string', 'str'):
            return []
        return [
            {'name': param_name, 'value': pattern, 'description': desc}
            for pattern, desc in self.XSS_PATTERNS
        ]


class NumberBoundaryTestStrategy:
    """数字边界值测试策略"""

    def generate(self, param_name: str, param_min: Optional[float] = None,
                 param_max: Optional[float] = None) -> List[Dict[str, Any]]:
        """生成数字边界测试用例"""
        cases = [
            {'name': param_name, 'value': -1, 'description': '负数'},
            {'name': param_name, 'value': 0, 'description': '零'},
            {'name': param_name, 'value': 1, 'description': '一'},
        ]

        # 边界值
        if param_min is not None:
            cases.append({'name': param_name, 'value': param_min - 1, 'description': f'小于最小值 {param_min}'})
            cases.append({'name': param_name, 'value': param_min, 'description': f'最小值 {param_min}'})
        if param_max is not None:
            cases.append({'name': param_name, 'value': param_max, 'description': f'最大值 {param_max}'})
            cases.append({'name': param_name, 'value': param_max + 1, 'description': f'大于最大值 {param_max}'})

        # 极限值
        cases.append({'name': param_name, 'value': 2147483647, 'description': 'INT_MAX'})
        cases.append({'name': param_name, 'value': -2147483648, 'description': 'INT_MIN'})
        cases.append({'name': param_name, 'value': 1.7976931348623157e+308, 'description': 'DOUBLE_MAX'})
        cases.append({'name': param_name, 'value': 1e-10, 'description': '科学计数法'})
        cases.append({'name': param_name, 'value': float('inf'), 'description': '正无穷'})
        cases.append({'name': param_name, 'value': float('-inf'), 'description': '负无穷'})
        cases.append({'name': param_name, 'value': float('nan'), 'description': 'NaN'})

        return cases


class StringBoundaryTestStrategy:
    """字符串边界值测试策略"""

    def generate(self, param_name: str, min_length: Optional[int] = None,
                 max_length: Optional[int] = None) -> List[Dict[str, Any]]:
        """生成字符串边界测试用例"""
        cases = [
            {'name': param_name, 'value': '', 'description': '空字符串'},
            {'name': param_name, 'value': 'A', 'description': '单字符'},
            {'name': param_name, 'value': '中', 'description': '中文单字符'},
            {'name': param_name, 'value': '　', 'description': '全角空格'},
            {'name': param_name, 'value': '   ', 'description': '多个空格'},
            {'name': param_name, 'value': '\\n\\t\\r', 'description': '转义字符'},
            {'name': param_name, 'value': '\\x00\\xFF', 'description': '二进制字符'},
        ]

        if max_length:
            cases.append({'name': param_name, 'value': 'A' * max_length, 'description': f'长度 {max_length}'})
            cases.append({'name': param_name, 'value': 'A' * (max_length + 1), 'description': f'长度 {max_length + 1} 超过限制'})

        if min_length:
            cases.append({'name': param_name, 'value': 'A' * (min_length - 1), 'description': f'长度 {min_length - 1} 低于最小'})

        # 超长
        cases.append({'name': param_name, 'value': 'A' * 10000, 'description': '超长字符串 10000'})
        cases.append({'name': param_name, 'value': 'A' * 100000, 'description': '超长字符串 100000'})

        # Unicode
        cases.append({'name': param_name, 'value': '中' * 1000, 'description': '中文超长'})
        cases.append({'name': param_name, 'value': '𝕳𝖊𝖑𝖑𝖔', 'description': '特殊 Unicode'})
        cases.append({'name': param_name, 'value': '😀' * 100, 'description': 'emoji 超长'})

        return cases


class FormatTestStrategy:
    """格式校验测试策略"""

    FORMAT_TESTS = {
        'date': [
            ('2026-13-01', '无效月份'),
            ('2026-02-30', '无效日期'),
            ('26-05-06', '短年份'),
            ('2026/05/06', '斜杠分隔'),
            ('05-06-2026', '日月年'),
            ('20260506', '无分隔符'),
            ('2026-5-6', '单位数'),
            ('invalid', '无效字符串'),
        ],
        'datetime': [
            ('2026-05-06 25:00:00', '无效小时'),
            ('2026-05-06 12:60:00', '无效分钟'),
            ('2026-05-06 12:30:60', '无效秒'),
            ('2026/05/06 12:30:00', '斜杠分隔符'),
            ('invalid datetime', '无效字符串'),
        ],
        'email': [
            ('not_an_email', '无 @'),
            ('@hospital.com', '无用户名'),
            ('user@', '无域名'),
            ('user@hospital', '无 TLD'),
            ('user hospital.com', '含空格'),
        ],
        'phone': [
            ('1234567890', '过短'),
            ('12345678901234', '过长'),
            ('123-4567-8901', '含连字符'),
            ('(123) 456-7890', '含括号'),
            ('abc-def-ghij', '全字母'),
        ],
        'id_card': [
            ('123456789012345678', '18 位无效'),
            ('12345678901234567X', 'X 位置错误'),
            ('123456789', '过短'),
            ('aaaaaaaaa', '全字母'),
        ],
        'json': [
            ('{"key": invalid}', '无效 JSON 值'),
            ('{"key": }', '空值'),
            ('{"key"', '不完整 JSON'),
            ('[1, 2, 3', '不完整数组'),
            ('key: value', '非 JSON'),
        ],
    }

    def generate(self, param_name: str, format_type: str) -> List[Dict[str, Any]]:
        """生成格式错误测试用例"""
        tests = self.FORMAT_TESTS.get(format_type, [])
        return [
            {'name': param_name, 'value': value, 'description': desc}
            for value, desc in tests
        ]