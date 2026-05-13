"""
XSS 专项检测模块测试
"""

import pytest
from src.xss_tester import XSSTestStrategy, XSSTestCase


class TestXSSTestStrategy:
    """XSS 测试策略测试"""

    def setup_method(self):
        """每个测试方法前初始化"""
        self.strategy = XSSTestStrategy()

    def test_generate_returns_list(self):
        """测试 generate 返回列表"""
        result = self.strategy.generate("username", "string")
        assert isinstance(result, list)

    def test_generate_returns_xss_cases(self):
        """测试 generate 返回 XSS 测试用例"""
        result = self.strategy.generate("username", "string")
        assert len(result) > 0
        for case in result:
            assert isinstance(case, XSSTestCase)
            assert case.param_name == "username"

    def test_generate_with_non_string_type_returns_empty(self):
        """测试非 string 类型返回空列表"""
        result = self.strategy.generate("age", "integer")
        assert result == []
        result = self.strategy.generate("active", "boolean")
        assert result == []

    def test_generate_contains_payloads(self):
        """测试生成的用例包含多种 payload"""
        result = self.strategy.generate("input", "string")
        payloads = [case.payload for case in result]
        assert "<script>alert('XSS')</script>" in payloads
        assert "<img src=x onerror=alert('XSS')>" in payloads
        assert "<svg onload=alert('XSS')>" in payloads

    def test_generate_includes_classic_script(self):
        """测试包含经典 script 标签模式"""
        result = self.strategy.generate("username", "string")
        payloads = [case.payload for case in result]
        assert any("<script>" in p for p in payloads)

    def test_generate_includes_img_onerror(self):
        """测试包含 img onerror 模式"""
        result = self.strategy.generate("username", "string")
        payloads = [case.payload for case in result]
        assert any("onerror=alert" in p for p in payloads)

    def test_generate_includes_encoded_variants(self):
        """测试包含编码变体"""
        result = self.strategy.generate("username", "string")
        payloads = [case.payload for case in result]
        assert any("&#" in p for p in payloads)

    def test_generate_by_category_script(self):
        """测试按类别生成 - script"""
        result = self.strategy.generate_by_category("input", "script")
        assert len(result) > 0
        for case in result:
            # script 类别应包含 <script 标签或 script 关键词
            assert "<script" in case.payload or "script" in case.payload.lower()

    def test_generate_by_category_img(self):
        """测试按类别生成 - img"""
        result = self.strategy.generate_by_category("input", "img")
        assert len(result) > 0
        for case in result:
            assert "<img" in case.payload

    def test_generate_by_category_svg(self):
        """测试按类别生成 - svg"""
        result = self.strategy.generate_by_category("input", "svg")
        assert len(result) > 0
        for case in result:
            assert "<svg" in case.payload

    def test_generate_by_category_iframe(self):
        """测试按类别生成 - iframe"""
        result = self.strategy.generate_by_category("input", "iframe")
        assert len(result) > 0
        for case in result:
            assert "<iframe" in case.payload

    def test_generate_by_category_encoding(self):
        """测试按类别生成 - encoding"""
        result = self.strategy.generate_by_category("input", "encoding")
        assert len(result) > 0
        for case in result:
            # encoding 类别应包含编码特征：&# 或 % 或 \x 或 \\u 或 fromCharCode 或 <!-- 注释变体
            encoded_chars = ["&#", "%", "\\x", "\\u", "fromCharCode", "<!--"]
            assert any(enc in case.payload for enc in encoded_chars), f"payload '{case.payload}' missing encoding markers"

    def test_generate_high_severity_only(self):
        """测试仅生成高危用例"""
        result = self.strategy.generate_high_severity_only("username")
        assert len(result) > 0
        for case in result:
            assert case.severity == "high"

    def test_high_severity_includes_cookie_stealing(self):
        """测试高危用例包含 cookie 窃取模式"""
        result = self.strategy.generate_high_severity_only("username")
        payloads = [case.payload for case in result]
        assert any("cookie" in p.lower() or "document.cookie" in p for p in payloads)

    def test_determine_severity_cookie_high(self):
        """测试 cookie 相关为高危"""
        severity = self.strategy._determine_severity("窃取 cookie")
        assert severity == "high"

    def test_determine_severity_script_src_high(self):
        """测试外部脚本为高危"""
        severity = self.strategy._determine_severity("外部脚本")
        assert severity == "high"

    def test_determine_severity_medium(self):
        """测试中等严重性"""
        severity = self.strategy._determine_severity("onfocus 事件")
        assert severity == "medium"

    def test_get_all_payloads(self):
        """测试获取所有 payload"""
        payloads = self.strategy.get_all_payloads()
        assert isinstance(payloads, list)
        assert len(payloads) > 50
        assert "<script>alert('XSS')</script>" in payloads

    def test_get_payload_count(self):
        """测试获取 payload 总数"""
        count = self.strategy.get_payload_count()
        assert count > 50
        assert count == len(self.strategy.ALL_PATTERNS)

    def test_check_html_response_detects_xss(self):
        """测试检测响应中的 XSS"""
        response = "<html><body>Hello <script>alert('XSS')</script></body></html>"
        payload = "<script>alert('XSS')</script>"
        assert self.strategy.check_html_response(response, payload) is True

    def test_check_html_response_no_xss(self):
        """测试响应中无 XSS"""
        response = "<html><body>Hello &lt;script&gt;alert('XSS')&lt;/script&gt;</body></html>"
        payload = "<script>alert('XSS')</script>"
        assert self.strategy.check_html_response(response, payload) is False

    def test_check_html_response_empty(self):
        """测试空响应"""
        assert self.strategy.check_html_response("", "<script>alert(1)</script>") is False
        assert self.strategy.check_html_response(None, "<script>alert(1)</script>") is False

    def test_detect_stored_xss(self):
        """测试检测存储型 XSS"""
        response = "<html><body>Welcome user, <script>alert('XSS')</script></body></html>"
        payloads = [
            "<script>alert('XSS')</script>",
            "<img src=x onerror=alert(1)>",
        ]
        reflected = self.strategy.detect_stored_xss(response, payloads)
        assert len(reflected) == 1
        assert "<script>alert('XSS')</script>" in reflected

    def test_detect_stored_xss_multiple(self):
        """测试检测多个存储型 XSS"""
        response = "<html><body><script>alert(1)</script><img src=x onerror=alert(2)></body></html>"
        payloads = [
            "<script>alert(1)</script>",
            "<img src=x onerror=alert(2)>",
            "<svg onload=alert(3)>",
        ]
        reflected = self.strategy.detect_stored_xss(response, payloads)
        assert len(reflected) == 2
        assert "<script>alert(1)</script>" in reflected
        assert "<img src=x onerror=alert(2)>" in reflected

    def test_xss_case_dataclass(self):
        """测试 XSS 测试用例数据结构"""
        case = XSSTestCase(
            param_name="username",
            payload="<script>alert(1)</script>",
            description="测试用例",
            severity="high"
        )
        assert case.param_name == "username"
        assert case.payload == "<script>alert(1)</script>"
        assert case.severity == "high"

    def test_generate_by_category_all(self):
        """测试 category='all' 返回所有模式"""
        result = self.strategy.generate_by_category("input", "all")
        assert len(result) == len(self.strategy.ALL_PATTERNS)

    def test_generate_by_category_invalid(self):
        """测试无效类别返回空列表"""
        result = self.strategy.generate_by_category("input", "invalid_category")
        assert result == []

    def test_severity_defaults_to_high(self):
        """测试严重性默认为 high"""
        case = XSSTestCase(
            param_name="test",
            payload="<script>alert(1)</script>",
            description="测试"
        )
        assert case.severity == "high"