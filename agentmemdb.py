import sqlite3
import math
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent

# --- 1. SET UP THE DATABASE ---
DB_FILE = "chat_history.db"

def init_db():
    """Creates the database file and messages table if it doesn't exist yet."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            content TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def save_message(role: str, content: str):
    """Inserts a single message turn into the database."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO messages (role, content) VALUES (?, ?)", (role, content))
    conn.commit()
    conn.close()

def load_chat_history():
    """Fetches all past messages from the database formatted for the LangChain agent."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT role, content FROM messages ORDER BY id ASC")
    rows = cursor.fetchall()
    conn.close()
    
    # Format database rows into the structural list the agent needs
    return [{"role": row[0], "content": row[1]} for row in rows]

# Initialize the physical database file automatically
init_db()


# --- 2. SET UP THE AGENT ---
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

my_toolbox = [calculator]
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)

agent_executor = create_agent(
    model=llm, 
    tools=my_toolbox,
    system_prompt="You are a helpful assistant with persistent SQLite memory."
)


# --- 3. RUN THE APPLICATION LOOP ---
print("💾 Persistent Chatbot Initialized! Type 'exit' to stop.\n")

while True:
    user_input = input("You: ")
    if user_input.lower() == 'exit':
        print("Goodbye!")
        break
    
    if user_input.strip() == "":
        continue

    # A. Save user message to database instantly
    save_message("user", user_input)
    
    # B. Load the entire history from the database to build context
    current_context = load_chat_history()
    
    # C. Invoke the agent with the persistent history bundle
    response = agent_executor.invoke({"messages": current_context})
    
    # Extract the raw output content block from the last message in state
    raw_content = response['messages'][-1].content
    
    # ─── SAFE PARSING FIX ───
    # If Gemini returns a complex layout list, pull out just the text sentence
    if isinstance(raw_content, list) and len(raw_content) > 0:
        if isinstance(raw_content[0], dict) and 'text' in raw_content[0]:
            ai_answer = raw_content[0]['text']
        else:
            ai_answer = str(raw_content)
    else:
        ai_answer = str(raw_content)
        
    print(f"Gemini: {ai_answer}\n")
    
    # D. Save the clean text string to the database safely
    save_message("assistant", ai_answer)