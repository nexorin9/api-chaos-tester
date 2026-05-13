# 演示脚本 - 30 秒完成接口测试

## 场景

测试门诊费用上传接口，验证其在收到错误格式数据时的拒绝行为。

## 准备工作

1. 确保已安装依赖：
```bash
pip install -r requirements.txt
```

2. 进入项目目录：
```bash
cd api-chaos-tester
```

## 演示步骤（30 秒）

### 第 1 步：运行测试（10 秒）

```bash
python -m src.cli test --contracts data/sample_his_contracts.yaml --output output/ --report output/
```

预期输出：
```
加载契约文件: data/sample_his_contracts.yaml
契约: HIS接口契约 v1.0
端点数量: 4
生成测试用例: 1423 个
开始执行测试...
分析测试结果...
...
HTML 报告已生成: output/test_report.html
```

### 第 2 步：查看报告（10 秒）

打开 `output/test_report.html` 查看 HTML 报告。报告包含：
- 测试摘要（总用例数、通过数、漏洞数）
- 漏洞列表（按严重性高/中/低分组）
- 覆盖率图表（端点/参数/规则三维覆盖率）

### 第 3 步：理解结果（10 秒）

报告解读：
- **发现漏洞**：如果有任何漏洞，会用红色/橙色/蓝色标记
- **覆盖率**：越高越好，80% 以上为良好
- **缺口清单**：列出未覆盖的端点和参数，可帮助补充测试

## 预期输出示例

CLI 输出：
```
========== 测试摘要 ==========
总用例数：1423
通过：800
失败：623
漏洞：15

覆盖率：
  端点：100%
  参数：78%
  规则：65%

漏洞详情：
  [高危] SQL 注入 - POST /api/outpatient/charge
  [中危] 格式校验漏洞 - POST /api/register
  ...
```

HTML 报告打开后应显示：
- 顶部：项目标题和生成时间
- 摘要卡片：总用例数、漏洞数
- 漏洞列表：按严重性分组，每条包含端点、参数、描述
- 覆盖率图表：三个圆形图显示端点/参数/规则覆盖率

## 快捷命令

```bash
# 仅查看 CLI 输出（不生成报告）
python -m src.cli test --contracts data/sample_his_contracts.yaml

# 查看帮助
python -m src.cli --help
python -m src.cli test --help
```