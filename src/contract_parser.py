"""
契约解析器模块
从 YAML 文件加载 API 契约定义，解析为 Python 对象
"""

import yaml
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class ValidationRule:
    """校验规则"""
    min_length: Optional[int] = None
    max_length: Optional[int] = None
    pattern: Optional[str] = None
    enum: Optional[List[str]] = None
    minimum: Optional[float] = None
    maximum: Optional[float] = None

    @classmethod
    def from_dict(cls, data: Optional[Dict]) -> 'ValidationRule':
        if not data:
            return cls()
        return cls(
            min_length=data.get('min_length'),
            max_length=data.get('max_length'),
            pattern=data.get('pattern'),
            enum=data.get('enum'),
            minimum=data.get('minimum'),
            maximum=data.get('maximum')
        )


@dataclass
class Parameter:
    """参数定义"""
    name: str
    param_type: str
    required: bool = False
    description: str = ""
    default: Any = None
    validation: ValidationRule = field(default_factory=ValidationRule)
    items: Optional[Dict] = None
    properties: Optional[List['Parameter']] = None

    @classmethod
    def from_dict(cls, data: Dict) -> 'Parameter':
        validation = ValidationRule.from_dict(data.get('validation'))
        items = data.get('items')
        properties = None

        if data.get('properties'):
            properties = [cls.from_dict(p) for p in data['properties']]

        return cls(
            name=data['name'],
            param_type=data['type'],
            required=data.get('required', False),
            description=data.get('description', ''),
            default=data.get('default'),
            validation=validation,
            items=items,
            properties=properties
        )


@dataclass
class ExpectedResponse:
    """预期响应定义"""
    status_code: int = 200
    response_body_schema: Optional[Dict] = None
    description: str = ""

    @classmethod
    def from_dict(cls, data: Dict) -> 'ExpectedResponse':
        return cls(
            status_code=data.get('status_code', 200),
            response_body_schema=data.get('response_body_schema'),
            description=data.get('description', '')
        )


@dataclass
class Endpoint:
    """接口端点"""
    path: str
    method: str
    description: str = ""
    parameters: List[Parameter] = field(default_factory=list)
    expected_response: ExpectedResponse = field(default_factory=ExpectedResponse)
    tags: List[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, path: str, method: str, data: Dict) -> 'Endpoint':
        parameters = [Parameter.from_dict(p) for p in data.get('parameters', [])]
        expected_response = ExpectedResponse.from_dict(data.get('expected_response', {}))

        return cls(
            path=path,
            method=method.upper(),
            description=data.get('description', ''),
            parameters=parameters,
            expected_response=expected_response,
            tags=data.get('tags', [])
        )


@dataclass
class Contract:
    """契约定义"""
    name: str
    version: str
    description: str = ""
    endpoints: List[Endpoint] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def get_endpoint(self, path: str, method: str) -> Optional[Endpoint]:
        """根据路径和 method 获取端点"""
        for ep in self.endpoints:
            if ep.path == path and ep.method == method.upper():
                return ep
        return None

    def get_all_paths(self) -> List[str]:
        """获取所有端点路径"""
        return list(set(ep.path for ep in self.endpoints))

    def get_endpoints_by_tag(self, tag: str) -> List[Endpoint]:
        """根据 tag 获取端点"""
        return [ep for ep in self.endpoints if tag in ep.tags]


class ContractLoader:
    """契约加载器"""

    def __init__(self, schema_validator: Optional[callable] = None):
        self.schema_validator = schema_validator

    def load_from_file(self, file_path: str) -> Contract:
        """从 YAML 文件加载契约"""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"契约文件不存在: {file_path}")

        with open(path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)

        return self.parse_contract(data)

    def load_from_dict(self, data: Dict) -> Contract:
        """从字典加载契约"""
        return self.parse_contract(data)

    def parse_contract(self, data: Dict) -> Contract:
        """解析契约数据"""
        if self.schema_validator:
            self.schema_validator(data)

        endpoints = []
        endpoints_data = data.get('endpoints', {})

        if isinstance(endpoints_data, dict):
            for path, methods in endpoints_data.items():
                for method, details in methods.items():
                    endpoints.append(Endpoint.from_dict(path, method, details))
        elif isinstance(endpoints_data, list):
            for ep_data in endpoints_data:
                path = ep_data.get('path')
                method = ep_data.get('method')
                if path and method:
                    endpoints.append(Endpoint.from_dict(path, method, ep_data))

        return Contract(
            name=data.get('name', 'Unnamed Contract'),
            version=data.get('version', '1.0'),
            description=data.get('description', ''),
            endpoints=endpoints,
            metadata=data.get('metadata', {})
        )

    def validate_contract_structure(self, data: Dict) -> List[str]:
        """验证契约结构，返回错误列表"""
        errors = []

        if 'name' not in data:
            errors.append("缺少必填字段: name")

        if 'version' not in data:
            errors.append("缺少必填字段: version")

        endpoints = data.get('endpoints', {})
        if not endpoints:
            errors.append("缺少 endpoints 定义")
            return errors

        if isinstance(endpoints, dict):
            for path, methods in endpoints.items():
                if not isinstance(methods, dict):
                    errors.append(f"端点 {path} 的 methods 必须是字典")
                    continue
                for method, details in methods.items():
                    if 'parameters' in details:
                        for param in details['parameters']:
                            if 'name' not in param:
                                errors.append(f"端点 {path} 的参数缺少 name 字段")
                            if 'type' not in param:
                                errors.append(f"端点 {path} 的参数 {param.get('name', 'unknown')} 缺少 type 字段")

        return errors