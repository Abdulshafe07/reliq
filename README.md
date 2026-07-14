# Autonomous AI-Driven Self-Healing CI/CD Pipeline System

A multi-agent AI system that autonomously detects, diagnoses, and remediates CI/CD pipeline failures on AWS through reasoning-driven automation.

## Architecture Overview

```
Pipeline Failure
       ↓
┌─────────────────────┐
│ Monitoring Agent    │  ← Detects failures, captures metadata
└─────────────────────┘
       ↓
┌─────────────────────┐
│ Log Analysis Agent  │  ← Extracts structured signals from logs
└─────────────────────┘
       ↓
┌─────────────────────┐
│ Root Cause Agent    │  ← Determines WHY failure occurred
└─────────────────────┘
       ↓
┌─────────────────────┐
│ Fix Generation      │  ← Generates remediation actions
│ (Future Extension)  │
└─────────────────────┘
```

## Project Structure

```
cicd-self-healing/
├── agents/
│   ├── __init__.py
│   ├── base_agent.py           # Abstract base class for all agents
│   ├── monitoring_agent.py     # Pipeline failure detection
│   ├── log_analysis_agent.py   # Log parsing and structuring
│   └── root_cause_agent.py     # Causal reasoning engine
├── data/
│   ├── __init__.py
│   └── synthetic_generator.py  # Generates realistic test data
├── models/
│   ├── __init__.py
│   └── schemas.py              # Data models and schemas
├── utils/
│   ├── __init__.py
│   └── helpers.py              # Utility functions
├── config/
│   └── settings.py             # Configuration management
├── tests/
│   └── test_agents.py          # Unit tests
├── main.py                     # Main orchestration entry point
└── requirements.txt            # Dependencies
```

## Agents

### 1. Pipeline Monitoring Agent
- **Type**: Deterministic, Rule-based
- **Purpose**: Fast, reliable failure detection
- **Inputs**: Pipeline status, exit codes, execution logs
- **Outputs**: Failure events with metadata

### 2. Log Analysis Agent  
- **Type**: LLM-powered (with fallback rules)
- **Purpose**: Convert unstructured logs to structured signals
- **Inputs**: CloudWatch logs, stack traces, build logs
- **Outputs**: Structured error classification

### 3. Root Cause Analysis Agent
- **Type**: Reasoning engine with causal inference
- **Purpose**: Determine WHY failures occurred
- **Inputs**: Structured errors, pipeline config, IaC context
- **Outputs**: Causal diagnosis with confidence scores

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the demonstration
python main.py

# Run with specific scenario
python main.py --scenario iam_permission

# Run all tests
python -m pytest tests/
```

## Synthetic Data Scenarios

The system includes realistic synthetic data for:
- IAM permission failures (ECR, ECS, S3, Lambda)
- Docker build failures
- Terraform infrastructure drift
- Network connectivity issues
- Secret/environment variable problems
- Service quota exceeded errors

## Usage Example

```python
from agents import MonitoringAgent, LogAnalysisAgent, RootCauseAgent
from data import SyntheticDataGenerator

# Generate test failure
generator = SyntheticDataGenerator()
failure_event = generator.generate_failure("iam_permission")

# Run agent pipeline
monitoring = MonitoringAgent()
log_analyzer = LogAnalysisAgent()
rca = RootCauseAgent()

# Detect and analyze
detection = monitoring.analyze(failure_event)
structured = log_analyzer.analyze(detection)
diagnosis = rca.analyze(structured)

print(diagnosis.root_cause)
print(diagnosis.recommended_fix)
```

## License

MIT License