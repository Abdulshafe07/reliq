# System Architecture

## Overview

RELIQ is a multi-agent AI system that autonomously detects, diagnoses, and provides remediation recommendations for CI/CD pipeline failures on AWS.

## Technology Stack

```
┌─────────────────────────────────────────────────────────────┐
│                     RELIQ Architecture                       │
└─────────────────────────────────────────────────────────────┘

┌──────────────────┐
│  LangGraph       │  ← Orchestration Layer
│  State Machine   │
└────────┬─────────┘
         │
         ├─────────────────────────────────────────────────┐
         │                                                 │
         ▼                                                 ▼
┌─────────────────────┐                        ┌─────────────────────┐
│   LangChain Core    │                        │   OpenAI GPT-4      │
│   - Prompts         │◄──────────────────────►│   - gpt-4           │
│   - Chains          │                        │   - Reasoning       │
│   - Output Parsers  │                        │   - Extraction      │
└─────────────────────┘                        └─────────────────────┘
         │
         ▼
┌─────────────────────┐
│   Pydantic Models   │  ← Type Safety & Validation
│   - Schemas         │
│   - Data Validation │
└─────────────────────┘
```

## Component Architecture

### 1. Data Layer (`models/`)

**File**: `models/schemas.py`

Core data models:
- `PipelineFailureEvent` - Raw failure input
- `MonitoringResult` - Detection output
- `StructuredError` - Parsed error data
- `LogAnalysisResult` - Structured log analysis
- `RootCauseDiagnosis` - Final diagnosis
- `AgentState` - LangGraph shared state

```python
PipelineFailureEvent
  ├── pipeline_name: str
  ├── stage: str
  ├── exit_code: int
  ├── timestamp: str
  ├── region: str
  ├── raw_logs: str
  └── metadata: Dict[str, Any]
```

### 2. Agent Layer (`agents/`)

#### 2.1 Pipeline Monitoring Agent
**File**: `agents/monitoring_agent.py`

```
Input: PipelineFailureEvent
  ↓
[Rule-Based Detection]
  ├── Exit code analysis
  ├── Stage classification
  └── Log excerpt extraction
  ↓
[LLM Initial Assessment]
  ├── Severity classification
  ├── Quick diagnosis
  └── Deployment blocker detection
  ↓
Output: MonitoringResult
```

**Key Features**:
- Deterministic failure detection (exit code != 0)
- Intelligent stage mapping (BUILD, DEPLOY, INFRASTRUCTURE, etc.)
- LLM-powered severity assessment
- Fast, reliable triggering

#### 2.2 Log Analysis Agent
**File**: `agents/log_analysis_agent.py`

```
Input: MonitoringResult
  ↓
[LLM Log Parsing]
  ├── Extract AWS service
  ├── Classify error category
  ├── Identify affected resources
  └── Parse error details
  ↓
[Structured Output]
  ├── Service: ECR, ECS, Lambda, etc.
  ├── Category: IAM_PERMISSION, NETWORK, etc.
  ├── Resources: ARNs, names, IDs
  └── Confidence score
  ↓
Output: LogAnalysisResult
```

**Key Features**:
- Unstructured → Structured conversion
- AWS service detection
- Error categorization
- Confidence scoring
- Fallback parsing for LLM failures

#### 2.3 Root Cause Analysis Agent
**File**: `agents/root_cause_agent.py`

```
Input: LogAnalysisResult
  ↓
[Causal Reasoning Engine]
  ├── Symptom identification
  ├── Causal chain tracing
  ├── AWS service relationship analysis
  └── Context integration
  ↓
[Diagnosis Generation]
  ├── Root cause determination
  ├── Contributing factors
  ├── Affected components
  └── Reasoning chain
  ↓
[Fix Recommendation]
  ├── Minimal, precise fix
  ├── Priority classification
  └── Impact assessment
  ↓
Output: RootCauseDiagnosis
```

**Key Features**:
- Deep causal reasoning
- Multi-factor analysis
- Step-by-step reasoning chain
- Actionable remediation plans
- AWS-specific knowledge

### 3. Orchestration Layer (`main.py`)

**LangGraph Workflow**:

```python
StateGraph(AgentState)
    │
    ├─► [monitoring] → MonitoringAgent
    │        │
    │        ├─► failure_detected? No → END
    │        └─► failure_detected? Yes → [log_analysis]
    │
    ├─► [log_analysis] → LogAnalysisAgent
    │        │
    │        └─► [root_cause_analysis]
    │
    └─► [root_cause_analysis] → RootCauseAgent
             │
             └─► END
```

**State Flow**:

```
{
  failure_event: PipelineFailureEvent,
  monitoring_result: None → MonitoringResult,
  log_analysis_result: None → LogAnalysisResult,
  root_cause_diagnosis: None → RootCauseDiagnosis,
  next_step: None → "log_analysis" → "root_cause_analysis" → "end",
  error: None
}
```

### 4. Configuration Layer (`config/`)

**File**: `config/settings.py`

Environment variables:
- `OPENAI_API_KEY` - OpenAI API authentication
- `OPENAI_MODEL` - Model selection (gpt-4, gpt-3.5-turbo)
- `OPENAI_TEMPERATURE` - Creativity control
- AWS configuration (future use)

### 5. Utility Layer (`utils/`)

**File**: `utils/helpers.py`

- `load_synthetic_data()` - Parse synthetic failure scenarios
- `print_diagnosis()` - Pretty-print diagnosis results
- `save_diagnosis()` - Export to JSON

### 6. Data Layer (`data/`)

**File**: `data/synthetic_failures.txt`

7 realistic failure scenarios:
1. IAM Permission - ECR
2. ECS Deployment - Container Pull
3. Terraform Drift - Resource Exists
4. Docker Build - Network (VPC)
5. Secrets Manager - Lambda Permissions
6. Service Quota - EC2 vCPU
7. CloudFormation - RDS Configuration

## Agent Communication Protocol

### LangGraph Node Interface

Each agent implements `__call__(state: Dict[str, Any]) -> Dict[str, Any]`:

```python
def __call__(self, state: Dict[str, Any]) -> Dict[str, Any]:
    """
    LangGraph node function

    Args:
        state: Current workflow state

    Returns:
        Updated state with agent results
    """
    # 1. Extract input from state
    input_data = state.get("input_key")

    # 2. Perform agent logic
    result = self.analyze(input_data)

    # 3. Update state
    return {
        **state,
        "output_key": result,
        "next_step": "next_agent_name"
    }
```

### State Transitions

```
Initial State:
{
  failure_event: <event>,
  monitoring_result: None,
  log_analysis_result: None,
  root_cause_diagnosis: None,
  next_step: None,
  error: None
}

After MonitoringAgent:
{
  failure_event: <event>,
  monitoring_result: <result>,     ← Updated
  next_step: "log_analysis"        ← Updated
  ...
}

After LogAnalysisAgent:
{
  ...
  log_analysis_result: <result>,   ← Updated
  next_step: "root_cause_analysis" ← Updated
  ...
}

Final State:
{
  failure_event: <event>,
  monitoring_result: <result>,
  log_analysis_result: <result>,
  root_cause_diagnosis: <result>,  ← Updated
  next_step: "end"                 ← Updated
  ...
}
```

## LangChain Integration

### Prompt Engineering

Each agent uses `ChatPromptTemplate` with system and user messages:

```python
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert..."),
    ("user", "Analyze this: {input}")
])

chain = prompt | llm | output_parser
result = chain.invoke({"input": data})
```

### Output Parsing

`JsonOutputParser` ensures structured JSON output:

```python
parser = JsonOutputParser()
chain = prompt | llm | parser

# Returns Python dict automatically
result = chain.invoke(input_data)
```

## Error Handling Strategy

### 1. Agent-Level Fallbacks

Each agent has fallback logic when LLM fails:

```python
try:
    result = self.llm_chain.invoke(input)
except Exception:
    # Fallback to rule-based logic
    result = self.fallback_analysis(input)
```

### 2. State-Level Error Tracking

Errors are captured in state:

```python
{
  ...
  "error": "No monitoring result provided",
  "next_step": "end"
}
```

### 3. Graceful Degradation

System continues with reduced confidence rather than failing:

```python
RootCauseDiagnosis(
    root_cause="Unable to determine",
    confidence_score=0.5,  # Low confidence
    recommended_fix="Manual investigation required"
)
```

## Performance Characteristics

### Latency

```
MonitoringAgent:     ~2-3 seconds (1 LLM call)
LogAnalysisAgent:    ~3-5 seconds (1 LLM call)
RootCauseAgent:      ~5-8 seconds (1 LLM call)
─────────────────────────────────────────────
Total:               ~10-16 seconds per scenario
```

### Cost (GPT-4)

```
Per Scenario:        ~8,000-15,000 tokens
Cost:                ~$0.03-0.10 per analysis
```

**Cost Optimization**:
- Use GPT-3.5-turbo: ~80% cost reduction
- Cache results for identical failures
- Use fallback logic where possible

## Extensibility

### Adding New Agents

1. Create agent class in `agents/`
2. Implement `__call__(state) -> state` interface
3. Add to workflow in `main.py`:

```python
workflow.add_node("new_agent", new_agent)
workflow.add_edge("previous_agent", "new_agent")
```

### Adding New Error Categories

1. Update `ErrorCategory` enum in `models/schemas.py`
2. Update Log Analysis Agent prompt with new category
3. Update Root Cause Agent reasoning patterns

### Integration with Real Systems

Replace synthetic data loader with real integrations:

```python
# Future: CloudWatch integration
from boto3 import client

cloudwatch = client('logs')
logs = cloudwatch.get_log_events(...)

failure_event = PipelineFailureEvent(
    raw_logs=logs,
    ...
)
```

## Security Considerations

1. **API Key Management**: Use environment variables, never commit `.env`
2. **Input Validation**: Pydantic models validate all inputs
3. **Output Sanitization**: LLM outputs are parsed and validated
4. **Least Privilege**: Future AWS integration should use minimal IAM permissions

## Testing Strategy

### Unit Tests (`tests/test_agents.py`)

- Individual agent testing
- Mock LLM responses
- Fallback logic verification
- State transition validation

### Integration Tests

- End-to-end workflow testing
- Multiple scenario coverage
- Error path validation

### Synthetic Data Testing

- 7 realistic scenarios
- No AWS costs
- Unlimited test iterations

## Future Enhancements

1. **Fix Generation Agent** - Auto-generate Terraform/CloudFormation patches
2. **Validation Agent** - Dry-run and safety checks
3. **Execution Agent** - Auto-apply approved fixes
4. **Learning Agent** - Build knowledge graph from past failures
5. **Real-time Integration** - CloudWatch Logs, EventBridge
6. **Multi-cloud Support** - Azure, GCP error patterns

## Diagram: Complete System Flow

```
┌──────────────────────────────────────────────────────────────┐
│                    Input: Pipeline Failure                    │
│  (CloudWatch Logs, CodePipeline Event, GitHub Actions Log)   │
└────────────────────────┬─────────────────────────────────────┘
                         │
                         ▼
            ┌────────────────────────┐
            │  PipelineFailureEvent  │
            │  - pipeline_name       │
            │  - stage               │
            │  - exit_code           │
            │  - raw_logs            │
            │  - metadata            │
            └────────────┬───────────┘
                         │
                         ▼
            ╔════════════════════════╗
            ║ AGENT 1: MONITORING    ║
            ║ (Rule + LLM)           ║
            ╚════════════┬═══════════╝
                         │
                         ├─► Failure Detected?
                         │   └─► No → END
                         │   └─► Yes ↓
                         ▼
            ┌────────────────────────┐
            │  MonitoringResult      │
            │  - failure_stage       │
            │  - severity            │
            │  - initial_assessment  │
            └────────────┬───────────┘
                         │
                         ▼
            ╔════════════════════════╗
            ║ AGENT 2: LOG ANALYSIS  ║
            ║ (LLM-powered)          ║
            ╚════════════┬═══════════╝
                         │
                         ▼
            ┌────────────────────────┐
            │  LogAnalysisResult     │
            │  - structured_errors   │
            │  - key_findings        │
            │  - analysis_summary    │
            └────────────┬───────────┘
                         │
                         ▼
            ╔════════════════════════╗
            ║ AGENT 3: ROOT CAUSE    ║
            ║ (Reasoning Engine)     ║
            ╚════════════┬═══════════╝
                         │
                         ▼
            ┌────────────────────────┐
            │  RootCauseDiagnosis    │
            │  - root_cause          │
            │  - reasoning_chain     │
            │  - recommended_fix     │
            │  - confidence_score    │
            └────────────┬───────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────────┐
│                    Output: Diagnosis                        │
│  - Clear root cause explanation                            │
│  - Step-by-step reasoning                                  │
│  - Actionable remediation plan                             │
│  - Priority and impact assessment                          │
└────────────────────────────────────────────────────────────┘
```

---

**Built with**: LangChain • LangGraph • OpenAI GPT-4 • Pydantic • Python 3.9+
