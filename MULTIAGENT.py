from typing import TypedDict

from langgraph.graph import START, END, StateGraph

# ---------------------------------------------------------------------------
# Your tools. Falls back to stubs if tools.py is not next to this file,
# so the bot still runs end to end while you test the WhatsApp side.
# ---------------------------------------------------------------------------
try:
    from tools import Query_Genrator_tool, Rag_pipeline_tool, select_tool
except ImportError:
    print("WARNING: tools.py not found, using stub tools")

    def select_tool(question):
        return "rag_pipeline" if "policy" in question.lower() else "query_generator"

    def Query_Genrator_tool(file_obj, question):
        return "[stub] DB agent got: " + question

    def Rag_pipeline_tool(file_obj, question):
        return "[stub] Files agent got: " + question


# Put your real files here (relative to where you run whatsapp.py)
TEXT_FILES = ["company_policy.txt"]


class AgentState(TypedDict):
    question: str
    answer: str
    next_node: str
    db_files: list
    text_files: list
    status: str
    tool: str


def select_db_files(question):
    question = question.lower()
    if "project" in question:
        return ["employee_project_details.csv"]
    return ["employee_details.csv"]


def query_generator_tool(files, question):
    with open(files[0], "rb") as f:
        return Query_Genrator_tool(f, question)


def rag_pipeline_tool(files, question):
    if not files:
        return "No text files are configured for this question."
    with open(files[0], "rb") as f:
        return Rag_pipeline_tool(f, question)


def routing_function(state: AgentState):
    return state["next_node"]


def Supervisor_Agent(state: AgentState):
    if state.get("answer"):
        return {"next_node": "END"}

    if not state.get("status"):
        return {"next_node": "Select_Agent"}

    if state["status"] == "select_agent_done":
        if state.get("tool") == "rag_pipeline":
            return {"next_node": "Files_Agent"}
        return {"next_node": "DB_Agent"}

    return {"next_node": "END"}


def Select_Agent(state: AgentState):
    tool = select_tool(state["question"])
    return {"status": "select_agent_done", "tool": tool}


def DB_Agent(state: AgentState):
    files = select_db_files(state["question"])
    answer = query_generator_tool(files, state["question"])
    return {"answer": str(answer) or "No answer found."}


def Files_Agent(state: AgentState):
    files = state.get("text_files") or TEXT_FILES
    answer = rag_pipeline_tool(files, state["question"])
    return {"answer": str(answer) or "No answer found."}


graph = StateGraph(AgentState)
graph.add_node("Supervisor_Agent", Supervisor_Agent)
graph.add_node("Select_Agent", Select_Agent)
graph.add_node("DB_Agent", DB_Agent)
graph.add_node("Files_Agent", Files_Agent)

graph.add_edge(START, "Supervisor_Agent")
graph.add_conditional_edges(
    "Supervisor_Agent",
    routing_function,
    {
        "Select_Agent": "Select_Agent",
        "DB_Agent": "DB_Agent",
        "Files_Agent": "Files_Agent",
        "END": END,
    },
)
graph.add_edge("Select_Agent", "Supervisor_Agent")
graph.add_edge("DB_Agent", "Supervisor_Agent")
graph.add_edge("Files_Agent", "Supervisor_Agent")

multi_agent = graph.compile()


def run_agents(question):
    result = multi_agent.invoke(
        {
            "question": question,
            "answer": "",
            "next_node": "",
            "db_files": [],
            "text_files": TEXT_FILES,
            "status": "",
            "tool": "",
        }
    )
    return result.get("answer") or "Sorry, I could not find an answer."


if __name__ == "__main__":
    print(run_agents("How many employees work in the company?"))