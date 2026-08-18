"""
Graph assembly
Flow:
    START -> supervisor
    supervisor routes to: physics / websearch / answer  (agents loop back)
                       or: finish -> should_summarize? -> summarize -> END
                                                       -> END
"""
from langgraph.graph import END, START, StateGraph

from app.database import get_checkpointer
from app.graph.nodes.answer_agent import answer_agent
from app.graph.nodes.websearch_agent import websearch_agent
from app.graph.nodes.websearch_agent import websearch_agent
from app.graph.nodes.physics_agent import physics_agent
from app.graph.nodes.supervisor import supervisor

from app.graph.nodes.summarize import should_summarize, summarize_conversation
from app.graph.state import State

def route_from_supervisor(state: State) -> str: 
    """
    After the supervisor runs, decide where to go. 

    If the supervisor chose an agent -> go there.
    If it chose 'finish' -> run the summarize check
    """
    next_agent = state["next_agent"]

    if next_agent in ("physics", "websearch", "answer"):
        return next_agent

    # next_agent == "finish". decide summarize vs finish
    return should_summarize(state)

def build_graph():
    """
    Assemble and compile the Langgraph agent.
    Flow:
        START → call_model → should_summarize?
                                ├─ yes → summarize → END
                                └─ no  → END

    Compiled with PostgresSaver checkpointer for
    persistent conversation memory across sessions.
    """
    checkpointer = get_checkpointer()

    builder = StateGraph(State)

    # Nodes 
    builder.add_node("supervisor", supervisor)
    builder.add_node("physics", physics_agent)
    builder.add_node("websearch", websearch_agent)
    builder.add_node("answer", answer_agent)
    builder.add_node("summarize", summarize_conversation)

    # Start at the supervisor
    builder.add_edge(START, "supervisor")

    # Supervisor routes to agent, to summarize or to END
    builder.add_conditional_edges(
        "supervisor",
        route_from_supervisor,
        {
            "physics": "physics",
            "websearch": "websearch", 
            "answer": "answer",
            "summarize": "summarize",
            "__end__": END,
        },
    )

    # Agents loops back to supervisor 
    builder.add_edge("physics", "supervisor")
    builder.add_edge("websearch", "supervisor")
    builder.add_edge("answer", "supervisor")

    # After summarizing, end
    builder.add_edge("summarize", END)

    return builder.compile(checkpointer=checkpointer)
