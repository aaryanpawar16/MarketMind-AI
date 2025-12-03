from langgraph.graph import StateGraph, END
from app.agents.state import AgentState
from app.agents.nodes.deduplication import deduplication_node
from app.agents.nodes.extraction import extraction_node

def build_market_mind_graph():
    """
    Constructs the Agent Workflow.
    Flow: Ingest -> Deduplication -> Extraction -> End
    """
    # 1. Initialize Graph
    workflow = StateGraph(AgentState)

    # 2. Add Nodes
    workflow.add_node("deduplicate", deduplication_node)
    workflow.add_node("extract", extraction_node)

    # 3. Define Edges
    # Start at Deduplication
    workflow.set_entry_point("deduplicate")
    
    # From Deduplication, go to Extraction
    workflow.add_edge("deduplicate", "extract")
    
    # From Extraction, end the process
    workflow.add_edge("extract", END)

    # 4. Compile
    return workflow.compile()