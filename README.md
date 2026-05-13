# API Chaos Tester - 接口契约穷举测试引擎

## 项目简介

用混沌工程思路，对医院核心系统（HIS/EMR/LIS/PACS）的接口契约做反事实测试——输入非法或边界数据，验证接口是否正确拒绝，输出测试覆盖率报告与漏洞清单。

## 核心功能

- **契约定义**：通过 YAML 定义接口契约（路径、方法、参数、校验规则、预期响应）
- **边界用例生成**：自动生成空值、超长、特殊字符、类型错误等测试用例
- **漏洞检测**：识别 SQL 注入、XSS、参数校验漏洞等安全问题
- **覆盖率统计**：计算端点、参数、规则三维覆盖率
- **多格式报告**：支持 CLI 彩色输出和 HTML 可视化报告

## 技术栈

- Python 3.8+
- pytest（测试框架）
- PyYAML（契约解析）
- Jinja2（HTML 报告模板）
- requests（HTTP 调用）
- rich（CLI 美化输出）

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 定义契约

创建 `contracts/my_api.yaml`：

```yaml
endpoints:
  - path: /api/patient
    method: POST
    parameters:
      - name: patient_id
        type: string
        required: true
        validation:
          pattern: "^P[0-9]{10}$"
    expected_status: 200
```

### 运行测试

```bash
python -m src.cli test --contracts contracts/my_api.yaml
```

### 生成报告

```bash
python -m src.cli report --output html
```

## 目录结构

```
api-chaos-tester/
├── src/                    # 源代码
│   ├── contract_parser.py  # 契约解析器
│   ├── test_case_generator.py  # 测试用例生成
│   ├── test_executor.py   # 测试执行器
│   ├── vulnerability_detector.py  # 漏洞检测
│   ├── coverage_calculator.py  # 覆盖率计算
│   ├── cli_reporter.py    # CLI 报告
│   ├── html_reporter.py   # HTML 报告
│   └── cli.py             # 命令行入口
├── data/                   # 契约定义文件
│   ├── contract_schema.yaml  # 契约 Schema
│   └── sample_*.yaml      # 示例契约
├── templates/              # HTML 报告模板
├── tests/                  # 单元测试
└── docs/                   # 文档
```

## 示例契约

项目附带 HIS、EMR、LIS 示例契约，可直接用于测试演示：

- `data/sample_his_contracts.yaml` - 医院信息系统接口
- `data/sample_emr_contracts.yaml` - 电子病历系统接口
- `data/sample_lis_contracts.yaml` - 检验信息系统接口

## 测试策略

1. **SQL 注入检测**：检测常见 SQL 注入模式
2. **XSS 检测**：检测跨站脚本攻击
3. **参数边界测试**：整数边界、字符串长度边界
4. **必填字段测试**：逐个省略必填参数
5. **格式校验测试**：日期、邮箱、手机号等格式

## 输出示例

```
========== 测试摘要 ==========
总用例数：150
通过：120
失败：25
漏洞：5

覆盖率：
  端点：80%
  参数：65%
  规则：45%
```

## 项目状态

本项目正在积极开发中。

## 详细使用说明

### 目录结构说明

```
api-chaos-tester/
├── src/                        # 源代码
│   ├── contract_parser.py     # 契约解析器
│   ├── test_case_generator.py # 测试用例生成器
│   ├── test_executor.py       # 测试执行器
│   ├── vulnerability_detector.py  # 漏洞检测引擎
│   ├── coverage_calculator.py # 覆盖率计算器
│   ├── cli_reporter.py        # CLI 彩色报告
│   ├── html_reporter.py       # HTML 报告生成器
│   ├── cli.py                 # 命令行入口
│   ├── mock_server.py         # Mock 服务器
│   ├── contract_validator.py  # 契约验证工具
│   ├── test_strategy.py       # 自定义测试策略
│   ├── test_logger.py         # 测试日志模块
│   ├── result_exporter.py     # 结果导出模块
│   ├── sql_injection_tester.py  # SQL 注入专项
│   ├── xss_tester.py          # XSS 专项
│   ├── type_boundary_tester.py  # 类型边界测试
│   ├── required_field_tester.py  # 必填字段测试
│   ├── format_tester.py       # 格式校验测试
│   └── concurrent_tester.py   # 并发测试
├── data/                       # 契约定义文件
│   ├── contract_schema.yaml   # 契约 Schema 定义
│   ├── sample_his_contracts.yaml  # HIS 示例契约
│   ├── sample_emr_contracts.yaml  # EMR 示例契约
│   └── sample_lis_contracts.yaml  # LIS 示例契约
├── templates/                  # HTML 报告模板
│   └── report.html.j2         # 报告模板
├── tests/                      # 单元测试
├── docs/                       # 文档
├── output/                     # 输出目录（测试结果、报告）
└── requirements.txt            # 项目依赖
```

### 快速开始

**1. 安装依赖**

```bash
pip install -r requirements.txt
```

**2. 查看帮助**

```bash
# 查看主帮助
python -m src.cli --help

# 查看 test 命令帮助
python -m src.cli test --help

# 查看 report 命令帮助
python -m src.cli report --help
```

**3. 使用示例契约运行测试**

```bash
# 运行测试（使用 Mock 服务器，无需真实 API）
python -m src.cli test --contracts data/sample_his_contracts.yaml --output output/ --report output/

# 或者不生成报告，只看 CLI 输出
python -m src.cli test --contracts data/sample_his_contracts.yaml
```

**4. 查看生成的报告**

生成的 HTML 报告位于 `output/test_report.html`，用浏览器打开即可查看。

### 契约定义语法

契约通过 YAML 文件定义，支持以下结构：

```yaml
name: "契约名称"           # 必填，契约名称
version: "1.0"             # 必填，版本号
description: "描述"         # 可选，契约描述

endpoints:                  # 必填，端点列表
  - path: "/api/xxx"       # 必填，接口路径
    method: "POST"          # 必填，HTTP 方法（GET/POST/PUT/DELETE）
    description: "接口描述"  # 可选，接口描述
    parameters:             # 参数列表
      - name: "param1"     # 参数名
        type: "string"     # 类型：string/number/integer/boolean/array/object
        required: true     # 是否必填
        validation:        # 校验规则（可选）
          min_length: 1     # 最小长度
          max_length: 100  # 最大长度
          pattern: "^[A-Za-z]+$"  # 正则表达式
          enum: ["value1", "value2"]  # 枚举值
          minimum: 0        # 数值最小值
          maximum: 100      # 数值最大值
    expected_status: 200    # 预期响应状态码
```

**完整示例**（见 `data/sample_his_contracts.yaml`）：

```yaml
name: "HIS接口契约"
version: "1.0"
endpoints:
  - path: /api/register
    method: POST
    parameters:
      - name: patient_id
        type: string
        required: true
        validation:
          min_length: 10
          max_length: 10
          pattern: "^[0-9]{10}$"
      - name: patient_name
        type: string
        required: true
        validation:
          min_length: 2
          max_length: 50
      - name: visit_date
        type: string
        required: true
        validation:
          pattern: "^\\d{4}-\\d{2}-\\d{2}$"
    expected_status: 200
```

### CLI 命令详解

**test 命令** - 运行接口测试

```bash
python -m src.cli test [选项]

选项:
  -c CONTRACT, --contracts CONTRACT
                        契约 YAML 文件路径（必填）
  -b BASE_URL, --base-url BASE_URL
                        API 基础 URL（可选，默认 http://localhost:8080）
  -k API_KEY, --api-key API_KEY
                        API 密钥（可选）
  -t TIMEOUT, --timeout TIMEOUT
                        请求超时时间，默认 30 秒
  -r RETRIES, --retries RETRIES
                        最大重试次数，默认 3
  -o OUTPUT, --output OUTPUT
                        输出目录（保存 JSON 格式测试结果）
  --report REPORT       生成 HTML 报告的输出目录
```

**示例**：

```bash
# 基本用法
python -m src.cli test --contracts data/sample_his_contracts.yaml

# 指定 API 地址和超时
python -m src.cli test --contracts data/sample_his_contracts.yaml --base-url http://localhost:8080 --timeout 60

# 生成完整报告
python -m src.cli test --contracts data/sample_his_contracts.yaml --output output/ --report output/

# 带 API 密钥
python -m src.cli test --contracts data/sample_his_contracts.yaml --base-url https://api.example.com --api-key YOUR_KEY
```

**report 命令** - 从已有结果生成报告

```bash
python -m src.cli report --input test_results.json --output report.html
```

### 报告解读

生成的 HTML 报告包含以下部分：

**1. 测试摘要**
- 总用例数：生成的测试用例总数
- 通过数：通过的测试数
- 失败数：失败的测试数
- 发现漏洞：检测到的安全问题数

**2. 漏洞列表**
- 按严重性分类：高危（红色）、中危（橙色）、低危（蓝色）
- 每个漏洞包含：
  - 类型：如 SQL 注入、XSS、参数校验漏洞等
  - 端点：发生漏洞的接口路径和方法
  - 参数：触发漏洞的参数名
  - 描述：漏洞的具体描述
  - 证据：实际的请求/响应数据
  - 建议：修复建议

**3. 测试覆盖率**
- 端点覆盖率：已测试端点数 / 总端点数
- 参数覆盖率：已测试参数数 / 总参数数
- 规则覆盖率：已测试校验规则数 / 总规则数
- 综合覆盖率：三维覆盖率的综合评分
- 覆盖率缺口：列出未覆盖的端点、参数、规则

**如何理解覆盖率**
- 覆盖率越高，说明测试越全面
- 缺口清单可以帮助你补充更多测试用例
- 建议将覆盖率提升到 80% 以上以获得较好的测试效果

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |