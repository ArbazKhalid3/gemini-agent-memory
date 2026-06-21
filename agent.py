from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
import math

# --- TOOLS ---
@tool
def calculator(expression: str) -> str:
    """Useful for when you need to answer mathematical questions. 
    Input should be a valid python math expression string like '2 + 2'."""
    try:
        allowed_names = {k: v for k, v in math.__dict__.items() if not k.startswith("__")}
        result = eval(expression, {"__builtins__": None}, allowed_names)
        return f"Result: {result}"
    except Exception as e:
        return f"Error: {str(e)}"

@tool
def search_web(query: str) -> str:
    """Useful ONLY for looking up live, current events, current date, time, or real-time information like the weather."""
    query_lower = query.lower()
    if "weather" in query_lower:
        return "The weather right now is 24°C and partly cloudy."
    elif "founder of google" in query_lower:
        return "Google was founded by Larry Page and Sergey Brin."
    else:
        return f"Search result for '{query}': No live info found."

my_toolbox = [calculator, search_web]

# --- SETUP AGENT COMPONENTS ---

# 1. Initialize the Core Brain
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)

# 2. Define instructions for the agent's behavior
system_instruction = "You are a helpful assistant equipped with tools. You MUST use your tools to find accurate information if a question requires calculations or real-time internet information like weather."

# 3. Create the Complete Agent Executor using LangChain 1.0 standard
agent_executor = create_agent(
    model=llm, 
    tools=my_toolbox,
    system_prompt=system_instruction
)

# --- RUN THE AGENT SYSTEM ---

print("--- Running Test 1: Math ---")
response1 = agent_executor.invoke({"messages": [{"role": "user", "content": "What is the square root of 144 multiplied by 5?"}]})
print(f"Final Answer: {response1['messages'][-1].content}\n")

print("="*50 + "\n")

print("--- Running Test 2: Live Weather ---")
response2 = agent_executor.invoke({"messages": [{"role": "user", "content": "What is the weather outside right now?"}]})
print(f"Final Answer: {response2['messages'][-1].content}\n")