from app.graph.nodes.supervisor import supervisor
from langchain_core.messages import HumanMessage

tests = [
    "what is string theory",
    "explain bigbang theory",
    "helo whats ur name",
    "explain quantum computing",
    "what episode Penny starts move in",
    "tq",
]

for q in tests: 
    state = {
        "messages": [HumanMessage(content=q)], "agent_hops": 0
    }
    result = supervisor(state)
    print(f"{result["next_agent"]:12} <- {q}")