"""
Main orchestration for CI/CD Self-Healing Pipeline System
Uses LangGraph for multi-agent workflow coordination

Agents (7 total):
  1. Pipeline Monitoring   — detect and classify failure
  2. Log Analysis          — extract structured errors
  3. Root Cause Analysis   — deep causal reasoning
  4. Fix Generation        — produce executable fix artifacts
  5. Validation            — safety checks and risk assessment
  6. Execution             — apply fix (dry-run or live AWS)
  7. Learning              — persist pattern to knowledge base
"""
import argparse
from typing import Dict, Any
from langgraph.graph import StateGraph, END
from config import settings
from models import PipelineFailureEvent, AgentState
from agents import (
    PipelineMonitoringAgent,
    LogAnalysisAgent,
    RootCauseAnalysisAgent,
    FixGenerationAgent,
    ValidationAgent,
    ExecutionAgent,
    LearningAgent,
)
from utils import (
    load_synthetic_data,
    print_diagnosis,
    print_fix_generation,
    print_validation,
    print_execution,
    print_learning,
    save_diagnosis,
)


def create_workflow(aws_mode: bool = False, auto_approve: bool = False) -> StateGraph:
    """
    Build the full 7-agent LangGraph workflow.

    Routing:
      monitoring → (failure?) → log_analysis → root_cause
                → fix_generation → validation → execution → learning → END
    """
    monitoring_agent = PipelineMonitoringAgent(
        model_name=settings.OPENAI_MODEL,
        temperature=settings.OPENAI_TEMPERATURE
    )
    log_analysis_agent = LogAnalysisAgent(
        model_name=settings.OPENAI_MODEL,
        temperature=0.0
    )
    root_cause_agent = RootCauseAnalysisAgent(
        model_name=settings.OPENAI_MODEL,
        temperature=0.2
    )
    fix_generation_agent = FixGenerationAgent(
        model_name=settings.OPENAI_MODEL,
        temperature=0.1
    )
    validation_agent = ValidationAgent(
        model_name=settings.OPENAI_MODEL,
        temperature=0.0
    )
    execution_agent = ExecutionAgent(
        aws_mode=aws_mode,
        auto_approve=auto_approve
    )
    learning_agent = LearningAgent()

    workflow = StateGraph(AgentState)

    workflow.add_node("monitoring", monitoring_agent)
    workflow.add_node("log_analysis", log_analysis_agent)
    workflow.add_node("root_cause_analysis", root_cause_agent)
    workflow.add_node("fix_generation", fix_generation_agent)
    workflow.add_node("validation", validation_agent)
    workflow.add_node("execution", execution_agent)
    workflow.add_node("learning", learning_agent)

    workflow.set_entry_point("monitoring")

    # ── Routing helpers ──────────────────────────────────────────────────────

    def _next(state, fallback="end"):
        return getattr(state, "next_step", None) or state.get("next_step", fallback) \
            if not hasattr(state, "next_step") else (state.next_step or fallback)

    def route_monitoring(state):
        ns = state.next_step if hasattr(state, "next_step") else state.get("next_step", "end")
        return END if (not ns or ns == "end") else "log_analysis"

    def route_log_analysis(state):
        ns = state.next_step if hasattr(state, "next_step") else state.get("next_step", "end")
        return END if (not ns or ns == "end") else "root_cause_analysis"

    def route_root_cause(state):
        ns = state.next_step if hasattr(state, "next_step") else state.get("next_step", "end")
        return END if (not ns or ns == "end") else "fix_generation"

    def route_fix_generation(state):
        ns = state.next_step if hasattr(state, "next_step") else state.get("next_step", "end")
        return END if (not ns or ns == "end") else "validation"

    def route_validation(state):
        ns = state.next_step if hasattr(state, "next_step") else state.get("next_step", "end")
        return END if (not ns or ns == "end") else "execution"

    def route_execution(state):
        ns = state.next_step if hasattr(state, "next_step") else state.get("next_step", "end")
        return END if (not ns or ns == "end") else "learning"

    # ── Edges ────────────────────────────────────────────────────────────────

    workflow.add_conditional_edges("monitoring",       route_monitoring,    {"log_analysis": "log_analysis",         END: END})
    workflow.add_conditional_edges("log_analysis",     route_log_analysis,  {"root_cause_analysis": "root_cause_analysis", END: END})
    workflow.add_conditional_edges("root_cause_analysis", route_root_cause, {"fix_generation": "fix_generation",     END: END})
    workflow.add_conditional_edges("fix_generation",   route_fix_generation,{"validation": "validation",             END: END})
    workflow.add_conditional_edges("validation",       route_validation,    {"execution": "execution",               END: END})
    workflow.add_conditional_edges("execution",        route_execution,     {"learning": "learning",                 END: END})
    workflow.add_edge("learning", END)

    return workflow.compile()


def run_analysis(
    scenario_number: int = 1,
    save_output: bool = False,
    aws_mode: bool = False,
    auto_approve: bool = False,
) -> None:
    """Run the complete 7-agent analysis workflow."""
    print("\n" + "=" * 80)
    print("  RELIQ — AI-Driven Self-Healing CI/CD Pipeline System")
    print("  7-Agent Workflow: Monitor → Analyze → Diagnose → Fix → Validate → Execute → Learn")
    print("=" * 80)

    if aws_mode:
        print("\n  ⚡ Mode: LIVE AWS EXECUTION")
    else:
        print("\n  🧪 Mode: DRY-RUN (use --aws for real execution)")

    try:
        settings.validate()
    except ValueError as e:
        print(f"\n❌ Configuration Error: {e}")
        return

    print(f"\n📁 Loading synthetic failure scenario #{scenario_number}...")
    try:
        scenario_data = load_synthetic_data(scenario_number)
    except Exception as e:
        print(f"❌ Error loading scenario: {e}")
        return

    failure_event = PipelineFailureEvent(
        pipeline_name=scenario_data["pipeline_name"],
        stage=scenario_data["stage"],
        exit_code=scenario_data["exit_code"],
        timestamp=scenario_data["timestamp"],
        region=scenario_data["region"],
        raw_logs=scenario_data["raw_logs"],
        metadata=scenario_data.get("metadata", {})
    )

    print(f"\n📊 Pipeline: {failure_event.pipeline_name}")
    print(f"   Stage: {failure_event.stage}  |  Exit Code: {failure_event.exit_code}  |  Region: {failure_event.region}")

    print("\n🔧 Initializing 7-agent workflow...")
    workflow = create_workflow(aws_mode=aws_mode, auto_approve=auto_approve)

    initial_state = {
        "failure_event": failure_event,
        "monitoring_result": None,
        "log_analysis_result": None,
        "root_cause_diagnosis": None,
        "fix_generation_result": None,
        "validation_result": None,
        "execution_result": None,
        "learning_result": None,
        "aws_mode": aws_mode,
        "auto_approve": auto_approve,
        "next_step": None,
        "error": None,
    }

    print("\n⚙️  Executing agent pipeline...\n")
    print("   [1/7] 👁️  Pipeline Monitoring Agent    — detecting failure...")
    print("   [2/7] 📝 Log Analysis Agent            — extracting structured errors...")
    print("   [3/7] 🧠 Root Cause Analysis Agent     — diagnosing root cause...")
    print("   [4/7] 🔧 Fix Generation Agent          — generating fix artifacts...")
    print("   [5/7] 🛡️  Validation Agent              — safety checks & risk assessment...")
    print("   [6/7] 🚀 Execution Agent               — applying fix...")
    print("   [7/7] 📚 Learning Agent                — persisting pattern...\n")

    try:
        final_state = workflow.invoke(initial_state)

        # Handle both dict and Pydantic model state
        def get(key):
            return getattr(final_state, key, None) if hasattr(final_state, key) else final_state.get(key)

        error = get("error")
        if error:
            print(f"\n❌ Workflow Error: {error}")
            return

        # Print results from each stage
        diagnosis = get("root_cause_diagnosis")
        if diagnosis:
            print_diagnosis(diagnosis)

        fix_result = get("fix_generation_result")
        if fix_result:
            print_fix_generation(fix_result)

        validation = get("validation_result")
        if validation:
            print_validation(validation)

        execution = get("execution_result")
        if execution:
            print_execution(execution)

        learning = get("learning_result")
        if learning:
            print_learning(learning)

        if save_output and diagnosis:
            output_file = f"diagnosis_scenario_{scenario_number}.json"
            save_diagnosis(diagnosis, output_file)

    except Exception as e:
        print(f"\n❌ Workflow execution error: {e}")
        import traceback
        traceback.print_exc()


def main():
    parser = argparse.ArgumentParser(
        description="RELIQ — AI-Driven Self-Healing CI/CD Pipeline System"
    )
    parser.add_argument(
        "--scenario", type=int, default=1, choices=range(1, 8),
        help="Synthetic failure scenario to analyze (1-7)"
    )
    parser.add_argument(
        "--save", action="store_true",
        help="Save diagnosis output to JSON file"
    )
    parser.add_argument(
        "--list-scenarios", action="store_true",
        help="List available synthetic scenarios"
    )
    parser.add_argument(
        "--aws", action="store_true",
        help="Enable real AWS execution (default: dry-run)"
    )
    parser.add_argument(
        "--auto-approve", action="store_true",
        help="Skip human approval gate before execution"
    )

    args = parser.parse_args()

    if args.list_scenarios:
        print("\n📋 Available Synthetic Failure Scenarios:\n")
        scenarios = [
            "1. IAM Permission Failure — ECR (GetAuthorizationToken)",
            "2. ECS Deployment Failure — Cannot pull container image",
            "3. Terraform Drift Failure — Resource already exists",
            "4. Docker Build Failure — Network connectivity in VPC",
            "5. Secret Manager Access Failure — Lambda permissions",
            "6. Service Quota Exceeded — EC2 vCPU limit",
            "7. CloudFormation Rollback — RDS public access in private VPC",
        ]
        for s in scenarios:
            print(f"   {s}")
        print()
        return

    run_analysis(
        scenario_number=args.scenario,
        save_output=args.save,
        aws_mode=args.aws,
        auto_approve=args.auto_approve,
    )


if __name__ == "__main__":
    main()
