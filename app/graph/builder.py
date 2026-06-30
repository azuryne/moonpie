"""
Graph assembly

Flow: 
    START -> call_model -> should summarize ? 
                            - yes -> summarize + END
                            - no -> END

Compiled with durability="exit" - checkpoint only on completion
"""
from langgraph.graph import StateGraph, START, END
from app.graph.state import State
from app.graph.nodes.call_model import call_model 
from app.graph.nodes.summarize import summarize_conversation, should_summarize 
from app.database import get_checkpointer

def build_graph():
    """
    Assemble and compile the Langgraph agent.
    Flow:
        START → call_model → should_summarize?
                                ├─ yes → summarize → END
                                └─ no  → END

    Compiled with durability="exit" so PostgresSaver writes only one checkpoint per turn instead of per node 
    """
    checkpointer = get_checkpointer()

    builder = StateGraph(State)
    
    builder.add_node("call_model", call_model)
    builder.add_node("summarize", summarize_conversation)
    builder.add_edge(START, "call_model")
    builder.add_conditional_edges(
        "call_model", 
        should_summarize, 
        {"summarize": "summarize", "__end__": END}
    )
    builder.add_edge("summarize", END)

    return builder.compile(checkpointer=checkpointer)
