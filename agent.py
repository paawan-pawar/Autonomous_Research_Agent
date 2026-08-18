# ==============================
# AUTONOMOUS RESEARCH AGENT
# ==============================

# Install first:
# pip install langchain langchain-community ollama duckduckgo-search

from langchain_community.chat_models import ChatOllama
from langchain.agents import initialize_agent, Tool
from duckduckgo_search import DDGS

# ------------------------------
# 1. LLM SETUP (LOCAL - NO API KEY)
# ------------------------------
llm = ChatOllama(
    model="llama3",   # Make sure Ollama is running
    temperature=0.3
)

# ------------------------------
# 2. TOOL: WEB SEARCH
# ------------------------------
def search_tool(query):
    results = []
    with DDGS() as ddgs:
        for r in ddgs.text(query, max_results=5):
            results.append(r["body"])
    return "\n".join(results)

search = Tool(
    name="Search",
    func=search_tool,
    description="Useful for searching information from the internet"
)

# ------------------------------
# 3. CREATE AGENT
# ------------------------------
agent = initialize_agent(
    tools=[search],
    llm=llm,
    agent="zero-shot-react-description",
    verbose=True
)

# ------------------------------
# 4. REFLECTION FUNCTION
# ------------------------------
def reflect_and_improve(goal, result):
    prompt = f"""
    You are an AI evaluator.

    GOAL:
    {goal}

    RESULT:
    {result}

    Evaluate:
    1. Is the result complete?
    2. What is missing?
    3. Suggest a better refined goal.

    Only return improved goal.
    """

    improved_goal = llm.predict(prompt)
    return improved_goal.strip()

# ------------------------------
# 5. AUTONOMOUS LOOP
# ------------------------------
def autonomous_agent(goal, max_iterations=3):
    current_goal = goal
    final_result = ""

    for i in range(max_iterations):
        print(f"\n==============================")
        print(f"🔁 Iteration {i+1}")
        print(f"🎯 Goal: {current_goal}")
        print(f"==============================\n")

        # Act
        result = agent.run(current_goal)
        print("\n📊 RESULT:\n", result)

        final_result = result

        # Reflect
        improved_goal = reflect_and_improve(current_goal, result)
        print("\n🤔 IMPROVED GOAL:\n", improved_goal)

        # Stop if already good
        if "complete" in improved_goal.lower():
            print("\n✅ Task Completed Successfully!")
            break

        # Revise
        current_goal = improved_goal

    return final_result


# ------------------------------
# 6. RUN PROJECT
# ------------------------------
if __name__ == "__main__":
    user_goal = input("Enter your research goal: ")

    output = autonomous_agent(user_goal)

    print("\n\n🎯 FINAL OUTPUT:\n")
    print(output)