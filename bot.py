import os
from google import genai

# Initialize the client
client = genai.Client()

print("🤖 Chatbot Initialized! Type 'exit' or 'quit' to stop.\n")

while True:
    # 1. Capture user input
    user_input = input("You: ")
    
    # Check if the user wants to break out of the loop
    if user_input.lower() in ['exit', 'quit']:
        print("Goodbye!")
        break
        
    # 2. Send input to the model
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=user_input
        )
        
        # 3. Display the response
        print(f"\nGemini: {response.text}\n")
        
    except Exception as e:
        print(f"\nAn error occurred: {e}\n")