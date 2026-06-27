from langchain_core.messages import HumanMessage
from agent.graph import agent


def ask(question: str):
    print(f"\n{'='*50}")
    print(f"Q: {question}")
    print('='*50)

    result = agent.invoke({
        "messages":      [HumanMessage(content=question)],
        "tool_used":     "",
        "generated_sql": "",
        "sources":       []
    })

    print(f"A: {result['messages'][-1].content}")
    print(f"\nTool Used: {result['tool_used']}")
    if result['generated_sql']:
        print(f"SQL: {result['generated_sql']}")
    if result['sources']:
        print(f"Sources: {result['sources']}")


ask("What is the warranty on Dison products and how many Dison orders were placed?")
# ask("What is the return policy for electronics?")
# ask("How many completed orders do we have?")
# ask("Who are top 3 customers by total spend?")
# ask("What is the warranty on Dyson products and how many Dyson orders were placed?")