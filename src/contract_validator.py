"""
契约验证器模块
校验 YAML 契约定义的合法性，输出错误列表
"""

import re
from typing import Dict, List, Any, Optional
from contract_parser import Contract, Endpoint, Parameter, ValidationRule


def validate_contract(contract: Contract) -> List[str]:
    """
    校验契约定义完整性
    返回错误列表，为空表示校验通过
    """
    errors = []

    # 检查必填字段
    errors.extend(check_required_fields(contract))

    # 检查规则冲突
    errors.extend(check_rule_conflicts(contract))

    # 检查端点定义
    for endpoint in contract.endpoints:
        errors.extend(validate_endpoint(endpoint))

    return errors


def check_required_fields(contract: Contract) -> List[str]:
    """检查契约必填字段"""
    errors = []

    if not contract.name:
        errors.append("契约缺少 name 字段")

    if not contract.version:
        errors.append("契约缺少 version 字段")

    if not contract.endpoints:
        errors.append("契约缺少 endpoints 定义")

    return errors


def check_rule_conflicts(contract: Contract) -> List[str]:
    """检查规则冲突"""
    errors = []

    for endpoint in contract.endpoints:
        for param in endpoint.parameters:
            errors.extend(check_parameter_rule_conflicts(endpoint, param))

    return errors


def check_parameter_rule_conflicts(endpoint: Endpoint, param: Parameter) -> List[str]:
    """检查参数规则冲突"""
    errors = []
    validation = param.validation

    # min_length > max_length
    if (validation.min_length is not None and validation.max_length is not None
            and validation.min_length > validation.max_length):
        errors.append(
            f"端点 {endpoint.path} [{endpoint.method}] 参数 '{param.name}': "
            f"min_length({validation.min_length}) > max_length({validation.max_length})"
        )

    # minimum > maximum
    if (validation.minimum is not None and validation.maximum is not None
            and validation.minimum > validation.maximum):
        errors.append(
            f"端点 {endpoint.path} [{endpoint.method}] 参数 '{param.name}': "
            f"minimum({validation.minimum}) > maximum({validation.maximum})"
        )

    # min_length 为负数
    if validation.min_length is not None and validation.min_length < 0:
        errors.append(
            f"端点 {endpoint.path} [{endpoint.method}] 参数 '{param.name}': "
            f"min_length({validation.min_length}) 不能为负数"
        )

    # max_length 为负数
    if validation.max_length is not None and validation.max_length < 0:
        errors.append(
            f"端点 {endpoint.path} [{endpoint.method}] 参数 '{param.name}': "
            f"max_length({validation.max_length}) 不能为负数"
        )

    return errors


def validate_endpoint(endpoint: Endpoint) -> List[str]:
    """校验端点定义"""
    errors = []

    if not endpoint.path:
        errors.append(f"端点缺少 path 字段")

    if not endpoint.method:
        errors.append(f"端点 {endpoint.path} 缺少 method 字段")
    elif endpoint.method.upper() not in ('GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'OPTIONS', 'HEAD'):
        errors.append(f"端点 {endpoint.path} 的 method '{endpoint.method}' 不合法")

    # 检查参数定义
    param_names = set()
    for param in endpoint.parameters:
        if not param.name:
            errors.append(f"端点 {endpoint.path} 存在缺少 name 的参数")
            continue

        if param.name in param_names:
            errors.append(
                f"端点 {endpoint.path} [{endpoint.method}] 参数名 '{param.name}' 重复定义"
            )
        param_names.add(param.name)

        # 校验参数类型
        if param.param_type not in ('string', 'number', 'integer', 'boolean', 'array', 'object'):
            errors.append(
                f"端点 {endpoint.path} [{endpoint.method}] 参数 '{param.name}' "
                f"类型 '{param.param_type}' 不支持"
            )

    return errors


def validate_yaml_structure(data: Dict) -> List[str]:
    """
    直接校验 YAML 字典结构（不依赖 ContractLoader）
    用于在加载契约前做预检验
    """
    errors = []

    if not isinstance(data, dict):
        return ["契约文件格式错误：根对象必须是字典"]

    # 检查必填顶层字段
    if 'name' not in data:
        errors.append("缺少必填顶层字段: name")
    if 'version' not in data:
        errors.append("缺少必填顶层字段: version")

    # 检查 endpoints
    endpoints = data.get('endpoints', {})
    if not endpoints:
        errors.append("缺少 endpoints 定义")
        return errors

    if not isinstance(endpoints, (dict, list)):
        errors.append("endpoints 必须是字典或列表")
        return errors

    # 预检验端点数据
    if isinstance(endpoints, dict):
        for path, methods in endpoints.items():
            if not isinstance(methods, dict):
                errors.append(f"端点 {path} 的 methods 必须是字典")
                continue
            for method, details in methods.items():
                errors.extend(_validate_endpoint_details(path, method, details))
    elif isinstance(endpoints, list):
        for ep_data in endpoints:
            if not isinstance(ep_data, dict):
                errors.append("endpoints 列表中的项必须是字典")
                continue
            path = ep_data.get('path')
            method = ep_data.get('method')
            if not path:
                errors.append("端点缺少 path 字段")
            if not method:
                errors.append(f"端点 {path or 'unknown'} 缺少 method 字段")
            else:
                errors.extend(_validate_endpoint_details(path or 'unknown', method, ep_data))

    return errors


def _validate_endpoint_details(path: str, method: str, details: Dict) -> List[str]:
    """校验端点详情"""
    errors = []

    parameters = details.get('parameters', [])
    if not isinstance(parameters, list):
        errors.append(f"端点 {path} [{method}] 的 parameters 必须是列表")
        return errors

    param_names = set()
    for param in parameters:
        if not isinstance(param, dict):
            errors.append(f"端点 {path} [{method}] 的参数项必须是字典")
            continue

        param_name = param.get('name')
        if not param_name:
            errors.append(f"端点 {path} [{method}] 存在缺少 name 的参数")
        elif param_name in param_names:
            errors.append(f"端点 {path} [{method}] 参数名 '{param_name}' 重复定义")
        else:
            param_names.add(param_name)

        # 类型检查
        param_type = param.get('type')
        if not param_type:
            errors.append(f"端点 {path} [{method}] 参数 '{param_name}' 缺少 type")
        elif param_type not in ('string', 'number', 'integer', 'boolean', 'array', 'object'):
            errors.append(f"端点 {path} [{method}] 参数 '{param_name}' 类型 '{param_type}' 不支持")

        # 校验规则格式检查
        validation = param.get('validation')
        if validation and not isinstance(validation, dict):
            errors.append(f"端点 {path} [{method}] 参数 '{param_name}' 的 validation 必须是字典")

    return errors


class ContractValidationResult:
    """契约验证结果"""

    def __init__(self, errors: List[str]):
        self.errors = errors
        self.is_valid = len(errors) == 0

    def __str__(self) -> str:
        if self.is_valid:
            return "✓ 契约校验通过"
        lines = ["✗ 契约校验失败："]
        for i, err in enumerate(self.errors, 1):
            lines.append(f"  {i}. {err}")
        return "\n".join(lines)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "is_valid": self.is_valid,
            "error_count": len(self.errors),
            "errors": self.errors
        }