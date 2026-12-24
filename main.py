from langchain_ollama import ChatOllama
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from nodes import execute_sql, get_database_schema

llm = ChatOllama(
    model="qwen3:4b",
    temperature=0
)

MAX_ATTEMPTS = 3

class AgentState(TypedDict):
    question: str
    schema: str
    sql: str
    result: str
    error: str
    attempts: int

def get_schema(state: AgentState):

    schema = get_database_schema()

    print("\nDiscovered database schema:")
    print(schema)

    return {
        "schema": schema
    }

def get_question(state: AgentState):

    return {
        "question": "Which customers spent more than 100000?"
    }

def generate_sql(state: AgentState):

    attempts = state["attempts"] + 1

    print(f"\nGenerating SQL using Qwen - attempt {attempts}")

    question = state["question"]
    schema = state["schema"]

    prompt = f"""
You are an expert SQLite SQL generator.

Generate SQL to answer the user's question.

IMPORTANT RULES:

1. Use ONLY tables and columns that exist in the schema.
2. Generate executable SQLite SQL.
3. Return ONLY the SQL query.
4. Do NOT use markdown.
5. Do NOT explain the query.

DATABASE SCHEMA:
{schema}

USER QUESTION:
{question}

Generate the SQL query now.
"""

    response = llm.invoke(prompt)

    sql = response.content.strip()

    return {
        "sql": sql,
        "attempts": attempts
    }

def repair_sql(state: AgentState):

    attempts = state["attempts"] + 1

    print(f"\nRepairing SQL using Qwen - attempt {attempts}")

    question = state["question"]
    schema = state["schema"]
    previous_sql = state["sql"]
    error = state["error"]

    prompt = f"""
You are an expert SQLite SQL debugging agent.

The SQL query below failed during execution.

Your job is to correct the SQL while preserving the user's intended question.

IMPORTANT RULES:

1. Use ONLY tables and columns that exist in the schema.
2. Analyze the database error carefully.
3. Fix the previous SQL.
4. Do NOT repeat the same invalid table or column.
5. Return ONLY executable SQLite SQL.
6. Do NOT use markdown.
7. Do NOT explain your answer.

DATABASE SCHEMA:
{schema}

USER QUESTION:
{question}

PREVIOUS SQL:
{previous_sql}

DATABASE ERROR:
{error}

Generate the corrected SQL now.
"""

    response = llm.invoke(prompt)

    sql = response.content.strip()

    return {
        "sql": sql,
        "attempts": attempts
    }

def route_after_execution(state: AgentState):

    print("\nRouting...")
    print(f"Attempt: {state['attempts']}")
    print(f"Error: {state['error']}")
    print(f"Result: {state['result']}")

    if not state["error"]:
        return "success"

    if state["attempts"] >= MAX_ATTEMPTS:
        return "max_attempts"

    return "retry"


builder = StateGraph(AgentState)

builder.add_node("get_question", get_question)
builder.add_node("get_schema", get_schema)
builder.add_node("generate_sql", generate_sql)
builder.add_node("execute_sql", execute_sql)
builder.add_node("repair_sql", repair_sql)

builder.add_edge(START, "get_question")
builder.add_edge("get_question", "get_schema")
builder.add_edge("get_schema", "generate_sql")
builder.add_edge("generate_sql", "execute_sql")
builder.add_edge("repair_sql", "execute_sql")

builder.add_conditional_edges(
    "execute_sql",
    route_after_execution,
    {
        "success": END,
        "retry": "repair_sql",
        "max_attempts": END
    }
)

graph = builder.compile()

result = graph.invoke({
    "question": "",
    "schema": "",
    "sql": "",
    "result": "",
    "error": "",
    "attempts": 0
})

print("\nFinal State:")
print(result)