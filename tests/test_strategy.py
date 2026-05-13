"""
自定义测试策略单元测试
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from test_strategy import (
    StrategyConfig, BaseStrategy, CustomStrategy,
    ValueRangeStrategy, EnumExhaustStrategy, PatternMatchStrategy,
    StrategyLoader, create_default_strategy_loader
)


class TestStrategyConfig:
    def test_from_dict_basic(self):
        data = {
            'name': 'custom_strategy',
            'description': '自定义测试策略',
            'enabled': True,
            'priority': 50,
            'target_params': ['patient_id', 'patient_name'],
            'target_types': ['string'],
            'test_cases': [
                {'value': 'test1', 'description': '测试用例1'},
                {'value': 'test2', 'description': '测试用例2'}
            ]
        }
        config = StrategyConfig.from_dict(data)
        assert config.name == 'custom_strategy'
        assert config.description == '自定义测试策略'
        assert config.enabled is True
        assert config.priority == 50
        assert config.target_params == ['patient_id', 'patient_name']
        assert config.target_types == ['string']
        assert len(config.test_cases) == 2

    def test_from_dict_defaults(self):
        data = {'name': 'test'}
        config = StrategyConfig.from_dict(data)
        assert config.description == ''
        assert config.enabled is True
        assert config.priority == 100
        assert config.target_params == []
        assert config.target_types == []
        assert config.test_cases == []


class TestCustomStrategy:
    def test_generate_with_cases(self):
        config = StrategyConfig(
            name='custom',
            target_params=['patient_id'],
            target_types=['string'],
            test_cases=[
                {'value': 'test_value_1', 'description': '测试1'},
                {'value': 'test_value_2', 'description': '测试2'}
            ]
        )
        strategy = CustomStrategy(config)
        results = strategy.generate('patient_id', 'string')

        assert len(results) == 2
        assert results[0]['value'] == 'test_value_1'
        assert results[1]['value'] == 'test_value_2'

    def test_generate_with_param_placeholder(self):
        config = StrategyConfig(
            name='custom',
            target_params=['patient_id'],
            target_types=['string'],
            test_cases=[
                {'name': '{param}', 'value': 'test', 'description': '测试'}
            ]
        )
        strategy = CustomStrategy(config)
        results = strategy.generate('patient_id', 'string')

        assert len(results) == 1
        assert results[0]['name'] == 'patient_id'

    def test_generate_no_cases(self):
        config = StrategyConfig(name='empty', test_cases=[])
        strategy = CustomStrategy(config)
        results = strategy.generate('patient_id', 'string')
        assert len(results) == 0


class TestValueRangeStrategy:
    def test_generate_integer_range(self):
        config = StrategyConfig(name='value_range', target_types=['integer', 'int'])
        strategy = ValueRangeStrategy(config)

        validation = {'minimum': 0, 'maximum': 100}
        results = strategy.generate('age', 'integer', validation)

        assert len(results) == 5  # min-1, min, mid, max, max+1
        values = [r['value'] for r in results]
        assert -1 in values
        assert 0 in values
        assert 50 in values  # mid
        assert 100 in values
        assert 101 in values

    def test_generate_float_range(self):
        config = StrategyConfig(name='value_range', target_types=['number'])
        strategy = ValueRangeStrategy(config)

        validation = {'minimum': 0.0, 'maximum': 1.0}
        results = strategy.generate('score', 'number', validation)

        assert len(results) == 5  # min-0.001, min, mid, max, max+0.001
        values = [r['value'] for r in results]

    def test_generate_no_validation(self):
        config = StrategyConfig(name='value_range', target_types=['number'])
        strategy = ValueRangeStrategy(config)
        results = strategy.generate('price', 'number', None)
        assert len(results) == 0

    def test_generate_only_minimum(self):
        config = StrategyConfig(name='value_range', target_types=['integer', 'int'])
        strategy = ValueRangeStrategy(config)

        validation = {'minimum': 0}
        results = strategy.generate('age', 'integer', validation)

        assert len(results) == 2
        values = [r['value'] for r in results]
        assert -1 in values
        assert 0 in values

    def test_generate_only_maximum(self):
        config = StrategyConfig(name='value_range', target_types=['integer', 'int'])
        strategy = ValueRangeStrategy(config)

        validation = {'maximum': 100}
        results = strategy.generate('age', 'integer', validation)

        assert len(results) == 2
        values = [r['value'] for r in results]
        assert 100 in values
        assert 101 in values

    def test_generate_unsupported_type(self):
        config = StrategyConfig(name='value_range', target_types=['integer', 'int'])
        strategy = ValueRangeStrategy(config)
        results = strategy.generate('name', 'string', {'minimum': 0})
        assert len(results) == 0


class TestEnumExhaustStrategy:
    def test_generate_enum_values(self):
        config = StrategyConfig(name='enum_exhaust')
        strategy = EnumExhaustStrategy(config)

        validation = {'enum': ['内科', '外科', '儿科']}
        results = strategy.generate('department', 'string', validation)

        assert len(results) == 3
        values = [r['value'] for r in results]
        assert '内科' in values
        assert '外科' in values
        assert '儿科' in values

    def test_generate_no_enum(self):
        config = StrategyConfig(name='enum_exhaust')
        strategy = EnumExhaustStrategy(config)
        results = strategy.generate('department', 'string', {})
        assert len(results) == 0

    def test_generate_empty_enum(self):
        config = StrategyConfig(name='enum_exhaust')
        strategy = EnumExhaustStrategy(config)
        results = strategy.generate('department', 'string', {'enum': []})
        assert len(results) == 0


class TestPatternMatchStrategy:
    def test_generate_pattern_tests(self):
        config = StrategyConfig(name='pattern_match')
        strategy = PatternMatchStrategy(config)

        validation = {'pattern': r'^[0-9]{17}[0-9X]$'}  # 身份证格式
        results = strategy.generate('id_card', 'string', validation)

        assert len(results) > 0

    def test_generate_email_pattern(self):
        config = StrategyConfig(name='pattern_match')
        strategy = PatternMatchStrategy(config)

        # Pattern contains [@.] which triggers email detection
        validation = {'pattern': r'^[\w\.]+[@.][\w\.]+\.\w+$'}
        results = strategy.generate('email', 'string', validation)

        assert len(results) > 0

    def test_generate_no_pattern(self):
        config = StrategyConfig(name='pattern_match')
        strategy = PatternMatchStrategy(config)
        results = strategy.generate('name', 'string', {})
        assert len(results) == 0

    def test_generate_non_string_type(self):
        config = StrategyConfig(name='pattern_match')
        strategy = PatternMatchStrategy(config)
        results = strategy.generate('age', 'integer', {'pattern': r'^[0-9]+$'})
        assert len(results) == 0


class TestBaseStrategy:
    def test_is_applicable_by_type(self):
        config = StrategyConfig(name='test', target_types=['string', 'number'])
        strategy = CustomStrategy(config)

        assert strategy.is_applicable('name', 'string') is True
        assert strategy.is_applicable('name', 'number') is True
        assert strategy.is_applicable('name', 'integer') is False

    def test_is_applicable_by_name(self):
        config = StrategyConfig(name='test', target_params=['patient_id', 'patient_name'])
        strategy = CustomStrategy(config)

        assert strategy.is_applicable('patient_id', 'string') is True
        assert strategy.is_applicable('patient_name', 'string') is True
        assert strategy.is_applicable('doctor', 'string') is False

    def test_is_applicable_both_filters(self):
        config = StrategyConfig(name='test', target_types=['string'], target_params=['patient_id'])
        strategy = CustomStrategy(config)

        assert strategy.is_applicable('patient_id', 'string') is True
        assert strategy.is_applicable('patient_name', 'string') is False
        assert strategy.is_applicable('patient_id', 'number') is False

    def test_is_applicable_no_filters(self):
        config = StrategyConfig(name='test')
        strategy = CustomStrategy(config)

        assert strategy.is_applicable('any_name', 'any_type') is True


class TestStrategyLoader:
    def test_load_from_dict(self):
        data = {
            'custom_strategies': [
                {
                    'name': 'custom_strategy_1',
                    'description': '自定义策略1',
                    'enabled': True,
                    'priority': 50,
                    'target_params': ['patient_id'],
                    'test_cases': [
                        {'value': 'test1', 'description': '测试1'}
                    ]
                },
                {
                    'name': 'custom_strategy_2',
                    'description': '自定义策略2',
                    'enabled': False,  # 禁用
                    'priority': 60,
                    'test_cases': []
                }
            ],
            'builtin_strategies': {
                'value_range': {
                    'name': 'value_range',
                    'enabled': True,
                    'priority': 10
                }
            }
        }

        loader = StrategyLoader()
        strategies = loader.load_from_dict(data)

        # 只加载启用的策略
        assert len(strategies) == 2
        names = [s.config.name for s in strategies]
        assert 'custom_strategy_1' in names
        assert 'value_range' in names
        assert 'custom_strategy_2' not in names

    def test_load_sorted_by_priority(self):
        data = {
            'custom_strategies': [
                {
                    'name': 'low_priority',
                    'priority': 100,
                    'test_cases': [{'value': 'test', 'description': 'test'}]
                },
                {
                    'name': 'high_priority',
                    'priority': 10,
                    'test_cases': [{'value': 'test', 'description': 'test'}]
                }
            ]
        }

        loader = StrategyLoader()
        strategies = loader.load_from_dict(data)

        assert len(strategies) == 2
        assert strategies[0].config.name == 'high_priority'
        assert strategies[1].config.name == 'low_priority'

    def test_get_strategy(self):
        data = {
            'custom_strategies': [
                {
                    'name': 'my_strategy',
                    'test_cases': [{'value': 'test', 'description': 'test'}]
                }
            ]
        }

        loader = StrategyLoader()
        loader.load_from_dict(data)

        strategy = loader.get_strategy('my_strategy')
        assert strategy is not None
        assert strategy.config.name == 'my_strategy'

    def test_get_strategy_not_found(self):
        loader = StrategyLoader()
        loader.load_from_dict({})

        strategy = loader.get_strategy('nonexistent')
        assert strategy is None

    def test_get_applicable_strategies(self):
        data = {
            'custom_strategies': [
                {
                    'name': 'string_strategy',
                    'target_types': ['string'],
                    'test_cases': [{'value': 'test', 'description': 'test'}]
                },
                {
                    'name': 'number_strategy',
                    'target_types': ['number', 'integer'],
                    'test_cases': [{'value': 'test', 'description': 'test'}]
                },
                {
                    'name': 'all_strategy',
                    'test_cases': [{'value': 'test', 'description': 'test'}]
                }
            ]
        }

        loader = StrategyLoader()
        loader.load_from_dict(data)

        strategies = loader.get_applicable_strategies('patient_id', 'string')
        names = [s.config.name for s in strategies]
        assert 'string_strategy' in names
        assert 'all_strategy' in names
        assert 'number_strategy' not in names


class TestCreateDefaultStrategyLoader:
    def test_creates_all_builtin_strategies(self):
        loader = create_default_strategy_loader()

        assert len(loader.strategies) == 3
        names = [s.config.name for s in loader.strategies]
        assert 'value_range' in names
        assert 'enum_exhaust' in names
        assert 'pattern_match' in names

    def test_strategies_sorted_by_priority(self):
        loader = create_default_strategy_loader()

        priorities = [s.config.priority for s in loader.strategies]
        assert priorities == sorted(priorities)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])