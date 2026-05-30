# ===================== IMPORTS =====================
# Import LangGraph tools:
# - StateGraph → to build workflow graph
# - END → marks end of pipeline
from langgraph.graph import StateGraph, END
from agent.state import AgentState
from agent.nodes.resume_parser import resume_parser_node
from agent.nodes.jd_analyzer import jd_analyzer_node
from agent.nodes.gap_scorer import gap_scorer_node
from agent.nodes.resume_rewriter import resume_rewriter_node
from agent.nodes.pdf_generator import pdf_generator_node

# ===================== FLOW CONTROL =====================
# Decide whether pipeline should continue or stop
def _should_continue(state: dict) -> str:
    """Edge router — stop on any error, otherwise continue."""
     # If error exists and current step is "error"
    if state.get("error") and state.get("current_step") == "error":
        return "end"   # stop execution
    return "continue"    # continue pipeline

# ===================== CREATE WORKFLOW =====================
# Build the complete agent pipeline
def create_resume_agent():
    """Build and compile the LangGraph agentic pipeline."""
     # Initialize graph with shared state structure
    workflow = StateGraph(AgentState)

       # ===================== ADD NODES =====================
    # Each node = one step in pipeline

    # Add all nodes
    workflow.add_node("resume_parser", resume_parser_node)
    workflow.add_node("jd_analyzer", jd_analyzer_node)
    workflow.add_node("gap_scorer", gap_scorer_node)
    workflow.add_node("resume_rewriter", resume_rewriter_node)
    workflow.add_node("pdf_generator", pdf_generator_node)

    # Entry point
        # ===================== ENTRY POINT =====================
    # Define where pipeline starts
    workflow.set_entry_point("resume_parser")

    # Linear pipeline edges
        # ===================== PIPELINE EDGES =====================
    # Define execution order of nodes
    workflow.add_edge("resume_parser", "jd_analyzer")
    workflow.add_edge("jd_analyzer", "gap_scorer")
    workflow.add_edge("gap_scorer", "resume_rewriter")
    workflow.add_edge("resume_rewriter", "pdf_generator")
    # ===================== END NODE =====================
    # After PDF generation → stop execution
    workflow.add_edge("pdf_generator", END)
    # ===================== COMPILE GRAPH =====================
    # Convert defined workflow into executable agent
    return workflow.compile()


# Singleton agent instance
# ===================== AGENT INSTANCE =====================
# Create one reusable instance of the agent

resume_agent = create_resume_agent()



"""
======================== AGENT GRAPH WORKFLOW ========================

This file defines the complete workflow of the ResumeAI system
using LangGraph, connecting all processing steps (nodes) into a pipeline.

-------------------------- SIMPLE FLOW --------------------------

1. The system initializes a workflow graph using a shared state
   (AgentState), which carries data across all steps

2. It registers all nodes (agents), where each node performs a specific task:
   - resume_parser → converts raw resume into structured data
   - jd_analyzer → extracts structured information from job description
   - gap_scorer → compares resume with JD and calculates gaps
   - resume_rewriter → improves resume based on JD and gap analysis
   - pdf_generator → generates final PDF resume

3. The pipeline entry point is set to:
   → resume_parser (first step)

4. A linear execution flow (edges) is defined:
   resume_parser → jd_analyzer → gap_scorer →
   resume_rewriter → pdf_generator → END

5. At each step:
   - the node reads data from the shared state
   - processes it
   - updates the state
   - passes it to the next node

6. A routing mechanism checks for errors:
   - if an error occurs → pipeline stops
   - otherwise → continues execution

7. The workflow is compiled into an executable agent

8. A single reusable instance (resume_agent) is created
   to run the entire pipeline

-------------------------- KEY IDEA -----------------------------

Multiple agents connected in a pipeline
Each node:
✔ has a single responsibility
✔ works independently
✔ updates shared state

=> Result:
Modular, scalable, and production-ready AI system

================================================================
"""