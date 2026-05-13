# API Chaos Tester - Interface Contract Exhaustive Testing Engine

## Project Overview

Applying chaos engineering principles, this project performs counterfactual testing on interface contracts of hospital core systems (HIS/EMR/LIS/PACS) — feeding illegal or boundary data to verify whether interfaces correctly reject them, outputting test coverage reports and vulnerability checklists.

## Core Features

- **Contract Definition**: Define interface contracts via YAML (path, method, parameters, validation rules, expected responses)
- **Boundary Test Case Generation**: Automatically generate test cases for null values, over-length strings, special characters, type errors, etc.
- **Vulnerability Detection**: Identify SQL injection, XSS, parameter validation vulnerabilities and other security issues
- **Coverage Statistics**: Calculate three-dimensional coverage for endpoints, parameters, and rules
- **Multi-format Reports**: Support CLI color output and HTML visualization reports

## Tech Stack

- Python 3.8+
- pytest (testing framework)
- PyYAML (contract parsing)
- Jinja2 (HTML report templates)
- requests (HTTP calls)
- rich (CLI beautification)

## Quick Start

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Define a Contract

Create `contracts/my_api.yaml`:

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

### Run Tests

```bash
python -m src.cli test --contracts contracts/my_api.yaml
```

### Generate Reports

```bash
python -m src.cli report --output html
```

## Directory Structure

```
api-chaos-tester/
├── src/                    # Source code
│   ├── contract_parser.py  # Contract parser
│   ├── test_case_generator.py  # Test case generator
│   ├── test_executor.py   # Test executor
│   ├── vulnerability_detector.py  # Vulnerability detection
│   ├── coverage_calculator.py  # Coverage calculation
│   ├── cli_reporter.py    # CLI reporter
│   ├── html_reporter.py   # HTML reporter
│   └── cli.py             # CLI entry point
├── data/                   # Contract definition files
│   ├── contract_schema.yaml  # Contract schema
│   └── sample_*.yaml      # Sample contracts
├── templates/              # HTML report templates
├── tests/                  # Unit tests
└── docs/                   # Documentation
```

## Sample Contracts

The project includes HIS, EMR, and LIS sample contracts for immediate testing demos:

- `data/sample_his_contracts.yaml` - Hospital Information System interfaces
- `data/sample_emr_contracts.yaml` - Electronic Medical Record system interfaces
- `data/sample_lis_contracts.yaml` - Laboratory Information System interfaces

## Testing Strategies

1. **SQL Injection Detection**: Detect common SQL injection patterns
2. **XSS Detection**: Detect cross-site scripting attacks
3. **Parameter Boundary Testing**: Integer boundaries, string length boundaries
4. **Required Field Testing**: Omit required parameters one by one
5. **Format Validation Testing**: Date, email, phone number formats, etc.

## Output Example

```
========== Test Summary ==========
Total cases: 150
Passed: 120
Failed: 25
Vulnerabilities: 5

Coverage:
  Endpoints: 80%
  Parameters: 65%
  Rules: 45%
```

## Project Status

This project is under active development.

## Detailed Usage Guide

### Directory Structure Explained

```
api-chaos-tester/
├── src/                        # Source code
│   ├── contract_parser.py     # Contract parser
│   ├── test_case_generator.py # Test case generator
│   ├── test_executor.py       # Test executor
│   ├── vulnerability_detector.py  # Vulnerability detection engine
│   ├── coverage_calculator.py # Coverage calculator
│   ├── cli_reporter.py        # CLI color reporter
│   ├── html_reporter.py       # HTML report generator
│   ├── cli.py                 # CLI entry point
│   ├── mock_server.py         # Mock server
│   ├── contract_validator.py  # Contract validation tool
│   ├── test_strategy.py       # Custom test strategy
│   ├── test_logger.py         # Test logging module
│   ├── result_exporter.py     # Result export module
│   ├── sql_injection_tester.py  # SQL injection专项
│   ├── xss_tester.py          # XSS专项
│   ├── type_boundary_tester.py  # Type boundary testing
│   ├── required_field_tester.py  # Required field testing
│   ├── format_tester.py       # Format validation testing
│   └── concurrent_tester.py   # Concurrency testing
├── data/                       # Contract definition files
│   ├── contract_schema.yaml   # Contract schema definition
│   ├── sample_his_contracts.yaml  # HIS sample contracts
│   ├── sample_emr_contracts.yaml  # EMR sample contracts
│   └── sample_lis_contracts.yaml  # LIS sample contracts
├── templates/                  # HTML report templates
│   └── report.html.j2         # Report template
├── tests/                      # Unit tests
├── docs/                       # Documentation
├── output/                     # Output directory (test results, reports)
└── requirements.txt            # Project dependencies
```

### Quick Start

**1. Install Dependencies**

```bash
pip install -r requirements.txt
```

**2. View Help**

```bash
# Main help
python -m src.cli --help

# Test command help
python -m src.cli test --help

# Report command help
python -m src.cli report --help
```

**3. Run Tests with Sample Contracts**

```bash
# Run tests (using Mock server, no real API needed)
python -m src.cli test --contracts data/sample_his_contracts.yaml --output output/ --report output/

# Or skip report generation, just view CLI output
python -m src.cli test --contracts data/sample_his_contracts.yaml
```

**4. View Generated Reports**

The generated HTML report is at `output/test_report.html`, open it in a browser to view.

### Contract Definition Syntax

Contracts are defined via YAML files, supporting the following structure:

```yaml
name: "Contract Name"           # Required, contract name
version: "1.0"                   # Required, version number
description: "Description"       # Optional, contract description

endpoints:                       # Required, endpoint list
  - path: "/api/xxx"           # Required, interface path
    method: "POST"                # Required, HTTP method (GET/POST/PUT/DELETE)
    description: "Interface description"  # Optional, interface description
    parameters:                   # Parameter list
      - name: "param1"         # Parameter name
        type: "string"          # Type: string/number/integer/boolean/array/object
        required: true         # Whether required
        validation:             # Validation rules (optional)
          min_length: 1          # Minimum length
          max_length: 100        # Maximum length
          pattern: "^[A-Za-z]+$"  # Regular expression
          enum: ["value1", "value2"]  # Enum values
          minimum: 0              # Numeric minimum
          maximum: 100            # Numeric maximum
    expected_status: 200         # Expected response status code
```

**Full Example** (see `data/sample_his_contracts.yaml`):

```yaml
name: "HIS Interface Contract"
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

### CLI Commands Detailed

**test command** - Run interface tests

```bash
python -m src.cli test [options]

Options:
  -c CONTRACT, --contracts CONTRACT
                        Contract YAML file path (required)
  -b BASE_URL, --base-url BASE_URL
                        API base URL (optional, default http://localhost:8080)
  -k API_KEY, --api-key API_KEY
                        API key (optional)
  -t TIMEOUT, --timeout TIMEOUT
                        Request timeout in seconds (default 30)
  -r RETRIES, --retries RETRIES
                        Max retries (default 3)
  -o OUTPUT, --output OUTPUT
                        Output directory (save JSON format test results)
  --report REPORT       Output directory for HTML report generation
```

**Examples**:

```bash
# Basic usage
python -m src.cli test --contracts data/sample_his_contracts.yaml

# Specify API address and timeout
python -m src.cli test --contracts data/sample_his_contracts.yaml --base-url http://localhost:8080 --timeout 60

# Generate complete report
python -m src.cli test --contracts data/sample_his_contracts.yaml --output output/ --report output/

# With API key
python -m src.cli test --contracts data/sample_his_contracts.yaml --base-url https://api.example.com --api-key YOUR_KEY
```

**report command** - Generate reports from existing results

```bash
python -m src.cli report --input test_results.json --output report.html
```

### Report Interpretation

The generated HTML report contains the following sections:

**1. Test Summary**
- Total cases: Total number of generated test cases
- Passed: Number of passed tests
- Failed: Number of failed tests
- Vulnerabilities found: Number of security issues detected

**2. Vulnerability List**
- Classified by severity: High-risk (red), Medium-risk (orange), Low-risk (blue)
- Each vulnerability includes:
  - Type: e.g., SQL injection, XSS, parameter validation vulnerability, etc.
  - Endpoint: Interface path and method where the vulnerability occurred
  - Parameter: Parameter name that triggered the vulnerability
  - Description: Detailed description of the vulnerability
  - Evidence: Actual request/response data
  - Recommendation: Fix recommendations

**3. Test Coverage**
- Endpoint coverage: Tested endpoints / Total endpoints
- Parameter coverage: Tested parameters / Total parameters
- Rule coverage: Tested validation rules / Total validation rules
- Overall coverage: Comprehensive score of three-dimensional coverage
- Coverage gaps: List of uncovered endpoints, parameters, and rules

**Understanding Coverage**
- Higher coverage means more comprehensive testing
- The gap list helps you supplement more test cases
- It is recommended to raise coverage to above 80% for better testing results