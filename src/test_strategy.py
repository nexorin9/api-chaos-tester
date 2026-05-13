"""
自定义测试策略扩展模块
支持用户通过 YAML 配置自定义测试策略
"""

import yaml
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from abc import ABC, abstractmethod


@dataclass
class StrategyConfig:
    """策略配置"""
    name: str
    description: str = ""
    enabled: bool = True
    priority: int = 100  # 越小优先级越高
    target_params: List[str] = field(default_factory=list)  # 策略作用的参数名列表
    target_types: List[str] = field(default_factory=list)  # 策略作用的参数类型列表
    test_cases: List[Dict[str, Any]] = field(default_factory=list)  # 自定义测试用例

    @classmethod
    def from_dict(cls, data: Dict) -> 'StrategyConfig':
        return cls(
            name=data.get('name', 'Unnamed Strategy'),
            description=data.get('description', ''),
            enabled=data.get('enabled', True),
            priority=data.get('priority', 100),
            target_params=data.get('target_params', []),
            target_types=data.get('target_types', []),
            test_cases=data.get('test_cases', [])
        )


class BaseStrategy(ABC):
    """测试策略抽象基类"""

    def __init__(self, config: StrategyConfig):
        self.config = config

    @abstractmethod
    def generate(self, param_name: str, param_type: str,
                 param_validation: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """生成测试用例"""
        pass

    def is_applicable(self, param_name: str, param_type: str) -> bool:
        """检查策略是否适用于指定参数"""
        # 如果指定了目标参数类型列表，检查是否匹配
        if self.config.target_types:
            if param_type not in self.config.target_types:
                return False

        # 如果指定了目标参数名列表，检查是否匹配
        if self.config.target_params:
            if param_name not in self.config.target_params:
                return False

        return True


class CustomStrategy(BaseStrategy):
    """自定义测试策略"""

    def generate(self, param_name: str, param_type: str,
                param_validation: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """从预定义测试用例生成"""
        if not self.config.test_cases:
            return []

        results = []
        for tc in self.config.test_cases:
            # 复制用例并设置参数名
            new_tc = tc.copy()
            if 'name' not in new_tc or new_tc['name'] == '{param}':
                new_tc['name'] = param_name
            results.append(new_tc)
        return results


class ValueRangeStrategy(BaseStrategy):
    """值范围测试策略"""

    def generate(self, param_name: str, param_type: str,
                 param_validation: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """根据参数校验规则生成边界测试用例"""
        if param_type not in ('number', 'integer', 'int'):
            return []

        if not param_validation:
            return []

        cases = []
        minimum = param_validation.get('minimum')
        maximum = param_validation.get('maximum')

        if minimum is not None:
            cases.append({
                'name': param_name,
                'value': minimum - 0.001 if isinstance(minimum, float) else minimum - 1,
                'description': f'略小于最小值 {minimum}'
            })
            cases.append({
                'name': param_name,
                'value': minimum,
                'description': f'最小值 {minimum}'
            })

        if maximum is not None:
            cases.append({
                'name': param_name,
                'value': maximum + 0.001 if isinstance(maximum, float) else maximum + 1,
                'description': f'略大于最大值 {maximum}'
            })
            cases.append({
                'name': param_name,
                'value': maximum,
                'description': f'最大值 {maximum}'
            })

        if minimum is not None and maximum is not None:
            mid = (minimum + maximum) / 2
            cases.append({
                'name': param_name,
                'value': mid,
                'description': f'中间值 {mid}'
            })

        return cases


class EnumExhaustStrategy(BaseStrategy):
    """枚举类型穷举测试策略"""

    def generate(self, param_name: str, param_type: str,
                 param_validation: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """枚举类型每个值都测试"""
        if not param_validation:
            return []

        enum_values = param_validation.get('enum', [])
        if not enum_values:
            return []

        return [
            {
                'name': param_name,
                'value': val,
                'description': f'枚举值: {val}'
            }
            for val in enum_values
        ]


class PatternMatchStrategy(BaseStrategy):
    """正则匹配测试策略"""

    def generate(self, param_name: str, param_type: str,
                 param_validation: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """根据正则模式生成测试用例"""
        if param_type != 'string':
            return []

        if not param_validation:
            return []

        pattern = param_validation.get('pattern')
        if not pattern:
            return []

        cases = []

        # 符合格式的合法值
        import re
        try:
            # 生成几个符合模式的示例
            if '^[0-9]' in pattern:
                cases.append({'name': param_name, 'value': '12345678', 'description': '符合格式的数字字符串'})
            elif '^[A-Za-z]' in pattern:
                cases.append({'name': param_name, 'value': 'AbcDefGh', 'description': '符合格式的字母字符串'})
            elif '[@.]' in pattern:
                cases.append({'name': param_name, 'value': 'test@example.com', 'description': '符合格式的邮箱'})
        except re.error:
            pass

        return cases


class StrategyLoader:
    """策略加载器"""

    BUILTIN_STRATEGIES = {
        'value_range': ValueRangeStrategy,
        'enum_exhaust': EnumExhaustStrategy,
        'pattern_match': PatternMatchStrategy,
    }

    def __init__(self):
        self.strategies: List[BaseStrategy] = []

    def load_from_file(self, file_path: str) -> List['BaseStrategy']:
        """从 YAML 文件加载策略"""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"策略文件不存在: {file_path}")

        with open(path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)

        return self.load_from_dict(data)

    def load_from_dict(self, data: Dict) -> List['BaseStrategy']:
        """从字典加载策略"""
        strategies = []

        # 加载自定义策略
        custom_strategies = data.get('custom_strategies', [])
        for strat_data in custom_strategies:
            config = StrategyConfig.from_dict(strat_data)
            if config.enabled:
                strategy = CustomStrategy(config)
                strategies.append(strategy)

        # 加载内置策略配置
        builtin_configs = data.get('builtin_strategies', {})
        for strat_name, strat_config in builtin_configs.items():
            if strat_name in self.BUILTIN_STRATEGIES and strat_config.get('enabled', True):
                config = StrategyConfig.from_dict(strat_config)
                strategy_class = self.BUILTIN_STRATEGIES[strat_name]
                strategy = strategy_class(config)
                strategies.append(strategy)

        # 按优先级排序
        strategies.sort(key=lambda s: s.config.priority)

        self.strategies = strategies
        return strategies

    def get_strategy(self, name: str) -> Optional['BaseStrategy']:
        """根据名称获取策略"""
        for s in self.strategies:
            if s.config.name == name:
                return s
        return None

    def get_applicable_strategies(self, param_name: str, param_type: str) -> List['BaseStrategy']:
        """获取适用于指定参数的所有策略"""
        return [
            s for s in self.strategies
            if s.is_applicable(param_name, param_type)
        ]


def create_default_strategy_loader() -> StrategyLoader:
    """创建默认策略加载器（包含内置策略）"""
    loader = StrategyLoader()

    # 启用所有内置策略
    builtin_data = {
        'builtin_strategies': {
            'value_range': {
                'name': 'value_range',
                'description': '值范围边界测试策略',
                'enabled': True,
                'priority': 10
            },
            'enum_exhaust': {
                'name': 'enum_exhaust',
                'description': '枚举类型穷举测试策略',
                'enabled': True,
                'priority': 20
            },
            'pattern_match': {
                'name': 'pattern_match',
                'description': '正则匹配测试策略',
                'enabled': True,
                'priority': 30
            }
        }
    }

    loader.load_from_dict(builtin_data)
    return loader