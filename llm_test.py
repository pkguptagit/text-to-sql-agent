from langchain_ollama import ChatOllama


schema = """
Database schema:

customers:
- customer_id INTEGER
- name TEXT
- country TEXT

products:
- product_id INTEGER
- product_name TEXT
- price REAL

orders:
- order_id INTEGER
- customer_id INTEGER
- product_id INTEGER
- quantity INTEGER
- order_date TEXT

Relationships:

orders.customer_id → customers.customer_id
orders.product_id → products.product_id
"""


question = "Which customers spent more than 100000?"


prompt = f"""
You are a SQL expert.

Generate a SQLite SQL query to answer the user's question.

Use ONLY the tables and columns provided in the schema.

{schema}

User question:
{question}

Return ONLY the SQL query.
Do not include markdown.
Do not include explanations.
"""


llm = ChatOllama(
    model="qwen3:4b",
    temperature=0
)


response = llm.invoke(prompt)


print(response.content)