from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent

# Use your existing tools
@tool
def calculator(expression: str) -> str:
    """Useful for mathematical questions."""
    return f"Result: {eval(expression)}"

my_toolbox = [calculator]
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)

agent_executor = create_agent(
    model=llm, 
    tools=my_toolbox,
    system_prompt="You are a helpful assistant with memory."
)

# ─── THE MEMORY LIST ───
# This acts as our live session storage
chat_history = []

print("🤖 Agent with Memory initialized! Type 'exit' to stop.\n")

while True:
    user_input = input("You: ")
    if user_input.lower() == 'exit':
        break
        
    # 1. Append the new user message to our tracking list
    chat_history.append({"role": "user", "content": user_input})
    
    # 2. Pass the ENTIRE history bundle to the agent
    response = agent_executor.invoke({"messages": chat_history})
    
    # 3. Extract the clean answer text
    ai_answer = response['messages'][-1].content
    print(f"Gemini: {ai_answer}\n")
    
    # 4. Append the AI's response to the history so it remembers what it said!
    chat_history.append({"role": "assistant", "content": ai_answer})