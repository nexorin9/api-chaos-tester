"""
契约解析器单元测试
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from contract_parser import (
    ContractLoader, Contract, Endpoint, Parameter,
    ValidationRule, ExpectedResponse
)


class TestValidationRule:
    def test_from_dict_empty(self):
        rule = ValidationRule.from_dict(None)
        assert rule.min_length is None
        assert rule.max_length is None

    def test_from_dict_with_values(self):
        data = {
            'min_length': 1,
            'max_length': 100,
            'pattern': r'^[A-Z0-9]+$',
            'enum': ['A', 'B'],
            'minimum': 0,
            'maximum': 150
        }
        rule = ValidationRule.from_dict(data)
        assert rule.min_length == 1
        assert rule.max_length == 100
        assert rule.pattern == r'^[A-Z0-9]+$'
        assert rule.enum == ['A', 'B']
        assert rule.minimum == 0
        assert rule.maximum == 150


class TestParameter:
    def test_from_dict_basic(self):
        data = {
            'name': 'patient_id',
            'type': 'string',
            'required': True,
            'description': '患者ID'
        }
        param = Parameter.from_dict(data)
        assert param.name == 'patient_id'
        assert param.param_type == 'string'
        assert param.required is True
        assert param.description == '患者ID'

    def test_from_dict_with_validation(self):
        data = {
            'name': 'age',
            'type': 'integer',
            'required': False,
            'validation': {
                'minimum': 0,
                'maximum': 150
            }
        }
        param = Parameter.from_dict(data)
        assert param.validation.minimum == 0
        assert param.validation.maximum == 150


class TestContractLoader:
    def test_validate_contract_structure_valid(self):
        data = {
            'name': 'Test Contract',
            'version': '1.0',
            'endpoints': {
                '/api/test': {
                    'POST': {
                        'parameters': [
                            {'name': 'id', 'type': 'string'}
                        ]
                    }
                }
            }
        }
        loader = ContractLoader()
        errors = loader.validate_contract_structure(data)
        assert len(errors) == 0

    def test_validate_contract_structure_missing_name(self):
        data = {
            'version': '1.0',
            'endpoints': {}
        }
        loader = ContractLoader()
        errors = loader.validate_contract_structure(data)
        assert len(errors) > 0
        assert any('name' in e for e in errors)

    def test_validate_contract_structure_missing_endpoints(self):
        data = {
            'name': 'Test',
            'version': '1.0'
        }
        loader = ContractLoader()
        errors = loader.validate_contract_structure(data)
        assert len(errors) > 0

    def test_parse_contract_dict_format(self):
        data = {
            'name': 'Test Contract',
            'version': '1.0',
            'description': 'Test',
            'endpoints': {
                '/api/test': {
                    'POST': {
                        'description': 'Test endpoint',
                        'parameters': [
                            {'name': 'id', 'type': 'string', 'required': True}
                        ],
                        'expected_response': {
                            'status_code': 200
                        }
                    }
                }
            }
        }
        loader = ContractLoader()
        contract = loader.load_from_dict(data)
        assert contract.name == 'Test Contract'
        assert len(contract.endpoints) == 1
        assert contract.endpoints[0].path == '/api/test'
        assert contract.endpoints[0].method == 'POST'

    def test_get_endpoint(self):
        data = {
            'name': 'Test',
            'version': '1.0',
            'endpoints': {
                '/api/test': {
                    'POST': {'parameters': []}
                }
            }
        }
        loader = ContractLoader()
        contract = loader.load_from_dict(data)
        ep = contract.get_endpoint('/api/test', 'POST')
        assert ep is not None
        assert ep.path == '/api/test'

    def test_get_endpoint_not_found(self):
        data = {
            'name': 'Test',
            'version': '1.0',
            'endpoints': {
                '/api/test': {
                    'POST': {'parameters': []}
                }
            }
        }
        loader = ContractLoader()
        contract = loader.load_from_dict(data)
        ep = contract.get_endpoint('/api/nonexistent', 'POST')
        assert ep is None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])