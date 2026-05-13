"""
契约验证器单元测试
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from contract_validator import (
    validate_contract,
    check_required_fields,
    check_rule_conflicts,
    validate_endpoint,
    validate_yaml_structure,
    ContractValidationResult
)
from contract_parser import Contract, Endpoint, Parameter, ValidationRule, ExpectedResponse


class TestCheckRequiredFields:
    def test_valid_contract(self):
        contract = Contract(
            name="Test",
            version="1.0",
            endpoints=[
                Endpoint(path="/api/test", method="POST", parameters=[])
            ]
        )
        errors = check_required_fields(contract)
        assert len(errors) == 0

    def test_missing_name(self):
        contract = Contract(
            name="",
            version="1.0",
            endpoints=[]
        )
        errors = check_required_fields(contract)
        assert len(errors) > 0
        assert any('name' in e for e in errors)

    def test_missing_version(self):
        contract = Contract(
            name="Test",
            version="",
            endpoints=[]
        )
        errors = check_required_fields(contract)
        assert len(errors) > 0
        assert any('version' in e for e in errors)

    def test_missing_endpoints(self):
        contract = Contract(
            name="Test",
            version="1.0",
            endpoints=[]
        )
        errors = check_required_fields(contract)
        assert len(errors) > 0


class TestCheckRuleConflicts:
    def test_no_conflicts(self):
        param = Parameter(
            name="age",
            param_type="integer",
            validation=ValidationRule(minimum=0, maximum=150)
        )
        endpoint = Endpoint(
            path="/api/test",
            method="POST",
            parameters=[param]
        )
        errors = check_rule_conflicts(Contract(name="Test", version="1.0", endpoints=[endpoint]))
        assert len(errors) == 0

    def test_min_length_greater_than_max(self):
        param = Parameter(
            name="name",
            param_type="string",
            validation=ValidationRule(min_length=10, max_length=5)
        )
        endpoint = Endpoint(
            path="/api/test",
            method="POST",
            parameters=[param]
        )
        errors = check_rule_conflicts(Contract(name="Test", version="1.0", endpoints=[endpoint]))
        assert len(errors) > 0
        assert any('min_length' in e and 'max_length' in e for e in errors)

    def test_minimum_greater_than_maximum(self):
        param = Parameter(
            name="age",
            param_type="integer",
            validation=ValidationRule(minimum=100, maximum=50)
        )
        endpoint = Endpoint(
            path="/api/test",
            method="POST",
            parameters=[param]
        )
        errors = check_rule_conflicts(Contract(name="Test", version="1.0", endpoints=[endpoint]))
        assert len(errors) > 0
        assert any('minimum' in e and 'maximum' in e for e in errors)

    def test_negative_min_length(self):
        param = Parameter(
            name="name",
            param_type="string",
            validation=ValidationRule(min_length=-1)
        )
        endpoint = Endpoint(
            path="/api/test",
            method="POST",
            parameters=[param]
        )
        errors = check_rule_conflicts(Contract(name="Test", version="1.0", endpoints=[endpoint]))
        assert len(errors) > 0
        assert any('负数' in e for e in errors)


class TestValidateEndpoint:
    def test_valid_endpoint(self):
        endpoint = Endpoint(
            path="/api/test",
            method="POST",
            parameters=[
                Parameter(name="id", param_type="string")
            ]
        )
        errors = validate_endpoint(endpoint)
        assert len(errors) == 0

    def test_missing_path(self):
        endpoint = Endpoint(
            path="",
            method="POST",
            parameters=[]
        )
        errors = validate_endpoint(endpoint)
        assert len(errors) > 0

    def test_invalid_method(self):
        endpoint = Endpoint(
            path="/api/test",
            method="INVALID",
            parameters=[]
        )
        errors = validate_endpoint(endpoint)
        assert len(errors) > 0
        assert any('method' in e.lower() for e in errors)

    def test_duplicate_parameter_names(self):
        endpoint = Endpoint(
            path="/api/test",
            method="POST",
            parameters=[
                Parameter(name="id", param_type="string"),
                Parameter(name="id", param_type="integer"),
                Parameter(name="name", param_type="string")
            ]
        )
        errors = validate_endpoint(endpoint)
        assert len(errors) > 0
        assert any('重复' in e for e in errors)

    def test_unsupported_parameter_type(self):
        endpoint = Endpoint(
            path="/api/test",
            method="POST",
            parameters=[
                Parameter(name="data", param_type="unsupported")
            ]
        )
        errors = validate_endpoint(endpoint)
        assert len(errors) > 0
        assert any('类型' in e and '不支持' in e for e in errors)


class TestValidateYamlStructure:
    def test_valid_yaml_structure(self):
        data = {
            'name': 'Test',
            'version': '1.0',
            'endpoints': [
                {
                    'path': '/api/test',
                    'method': 'POST',
                    'parameters': [
                        {'name': 'id', 'type': 'string'}
                    ]
                }
            ]
        }
        errors = validate_yaml_structure(data)
        assert len(errors) == 0

    def test_missing_name(self):
        data = {
            'version': '1.0',
            'endpoints': []
        }
        errors = validate_yaml_structure(data)
        assert len(errors) > 0
        assert any('name' in e for e in errors)

    def test_missing_version(self):
        data = {
            'name': 'Test',
            'endpoints': []
        }
        errors = validate_yaml_structure(data)
        assert len(errors) > 0
        assert any('version' in e for e in errors)

    def test_missing_endpoints(self):
        data = {
            'name': 'Test',
            'version': '1.0'
        }
        errors = validate_yaml_structure(data)
        assert len(errors) > 0
        assert any('endpoints' in e for e in errors)

    def test_invalid_root_type(self):
        errors = validate_yaml_structure("not a dict")
        assert len(errors) > 0
        assert any('格式错误' in e for e in errors)


class TestContractValidationResult:
    def test_valid_result(self):
        result = ContractValidationResult([])
        assert result.is_valid is True
        assert len(result.errors) == 0
        assert "校验通过" in str(result)

    def test_invalid_result(self):
        result = ContractValidationResult([
            "缺少 name 字段",
            "缺少 version 字段"
        ])
        assert result.is_valid is False
        assert len(result.errors) == 2
        assert "校验失败" in str(result)

    def test_to_dict(self):
        result = ContractValidationResult(["error 1", "error 2"])
        d = result.to_dict()
        assert d['is_valid'] is False
        assert d['error_count'] == 2
        assert len(d['errors']) == 2


if __name__ == '__main__':
    pytest.main([__file__, '-v'])