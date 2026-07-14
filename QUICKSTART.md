# Quick Start Guide

## Prerequisites

- Python 3.9+
- OpenAI API Key
- Virtual environment support

## Installation

### Option 1: Automated Setup (Recommended)

```bash
# Run the setup script
./setup.sh

# Edit .env file and add your OpenAI API key
nano .env
```

### Option 2: Manual Setup

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env and add your OPENAI_API_KEY
nano .env
```

## Configuration

Edit `.env` file:

```bash
OPENAI_API_KEY=sk-your-api-key-here
OPENAI_MODEL=gpt-4
OPENAI_TEMPERATURE=0.1
```

## Usage

### List Available Scenarios

```bash
python main.py --list-scenarios
```

Output:
```
📋 Available Synthetic Failure Scenarios:

   1. IAM Permission Failure - ECR (GetAuthorizationToken)
   2. ECS Deployment Failure (Cannot pull container)
   3. Terraform Drift Failure (Resource already exists)
   4. Docker Build Failure (Network connectivity in VPC)
   5. Secret Manager Access Failure (Lambda permissions)
   6. Service Quota Exceeded (EC2 vCPU limit)
   7. CloudFormation Rollback (RDS public access in private VPC)
```

### Run Analysis on a Scenario

```bash
# Analyze scenario 1 (IAM Permission Failure)
python main.py --scenario 1

# Analyze and save output to JSON
python main.py --scenario 1 --save
```

### Expected Output

```
==================================================
🚀 RELIQ - AI-Driven Self-Healing CI/CD Pipeline System
==================================================

📁 Loading synthetic failure scenario #1...

📊 Analyzing failure in pipeline: prod-deployment-pipeline
   Stage: BUILD
   Exit Code: 1
   Region: us-east-1

🔧 Initializing multi-agent workflow...

⚙️  Executing agent pipeline...

   [1/3] 👁️  Pipeline Monitoring Agent - Detecting failure...
   [2/3] 📝 Log Analysis Agent - Extracting structured errors...
   [3/3] 🧠 Root Cause Analysis Agent - Diagnosing root cause...

================================================================================
ROOT CAUSE DIAGNOSIS
================================================================================

🔍 ROOT CAUSE:
   IAM role 'GithubActionsRole' lacks the ecr:GetAuthorizationToken permission...

📊 CONFIDENCE SCORE: 95.00%

🔗 CONTRIBUTING FACTORS:
   • Docker image built successfully locally
   • Authentication to ECR registry failed
   • IAM policy missing required action

⚠️  AFFECTED COMPONENTS:
   • GithubActionsRole (IAM Role)
   • ECR Registry: 123456789012.dkr.ecr.us-east-1.amazonaws.com

🧠 REASONING CHAIN:
   1. Docker build completed successfully, indicating code is valid
   2. Failure occurred during ECR authentication step
   3. Error message indicates AccessDeniedException for GetAuthorizationToken
   4. Root cause: IAM role lacks required ECR permissions

💊 RECOMMENDED FIX:
   Add the following policy to GithubActionsRole:
   {
     "Effect": "Allow",
     "Action": "ecr:GetAuthorizationToken",
     "Resource": "*"
   }

⚡ PRIORITY: HIGH

📈 ESTIMATED IMPACT:
   This will allow the CI/CD pipeline to authenticate with ECR and push Docker images

================================================================================
```

## Running Tests

```bash
# Activate virtual environment
source venv/bin/activate

# Run all tests
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ -v --cov=agents --cov=models
```

## Project Structure

```
reliq/
├── agents/                     # AI agents
│   ├── monitoring_agent.py    # Pipeline failure detection
│   ├── log_analysis_agent.py  # Log parsing and structuring
│   └── root_cause_agent.py    # Causal reasoning engine
├── models/                     # Data models
│   └── schemas.py             # Pydantic models
├── data/                       # Synthetic data
│   └── synthetic_failures.txt # Realistic failure scenarios
├── config/                     # Configuration
│   └── settings.py            # Settings management
├── utils/                      # Utilities
│   └── helpers.py             # Helper functions
├── tests/                      # Unit tests
│   └── test_agents.py         # Agent tests
├── main.py                     # Main entry point
├── requirements.txt            # Python dependencies
└── .env                        # Configuration (create from .env.example)
```

## How It Works

### 1. Pipeline Monitoring Agent
- **Type**: Rule-based with LLM assessment
- **Input**: Raw pipeline failure event
- **Output**: Failure detection with severity classification
- **Tech**: LangChain + OpenAI GPT-4

### 2. Log Analysis Agent
- **Type**: LLM-powered structured extraction
- **Input**: Raw unstructured logs
- **Output**: Structured error objects (service, category, resources)
- **Tech**: LangChain + OpenAI GPT-4

### 3. Root Cause Analysis Agent
- **Type**: Reasoning engine with causal inference
- **Input**: Structured errors + pipeline context
- **Output**: Root cause diagnosis with remediation plan
- **Tech**: LangChain + OpenAI GPT-4

### Workflow (LangGraph)

```
PipelineFailureEvent
        ↓
MonitoringAgent (detects failure)
        ↓
LogAnalysisAgent (extracts structured errors)
        ↓
RootCauseAgent (diagnoses and recommends fix)
        ↓
RootCauseDiagnosis (output)
```

## Troubleshooting

### "OPENAI_API_KEY is required" error

Make sure you've created a `.env` file and added your OpenAI API key:

```bash
cp .env.example .env
# Edit .env and add: OPENAI_API_KEY=sk-your-key-here
```

### Import errors

Make sure the virtual environment is activated and dependencies are installed:

```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Test failures

Some tests require an OpenAI API key. They will be skipped if the key is not set.

## Next Steps

1. ✅ Understand the system with synthetic scenarios
2. 🔧 Integrate with real AWS CloudWatch logs
3. 🤖 Add Fix Generation Agent
4. ✓ Add Validation Agent
5. 🚀 Add Execution Agent (automated remediation)
6. 📊 Add Learning Agent (continuous improvement)

## Cost Considerations

- GPT-4 API calls: ~$0.03-0.10 per scenario analysis
- Use GPT-3.5-turbo for lower costs (change OPENAI_MODEL in .env)
- Synthetic data is free and unlimited for testing

## Support

For issues or questions:
- Review the README.md
- Check Project_Details.md for architecture details
- Examine the synthetic_failures.txt for scenario details
