import streamlit as st
from google import genai

# 1. Initialize the Gemini Client
# Streamlit will automatically read your exported GEMINI_API_KEY from the terminal!
client = genai.Client()

# 2. Design the Web Page Elements
st.set_page_config(page_title="Gemini AI Assistant", page_icon="🤖")
st.title("🤖 AI Assistant Portal")
st.write("Welcome, Arbaz! Type your question below to chat with Gemini.")

# 3. Create the Text Input Box
user_query = st.text_input("Ask anything:", placeholder="Type your message here...")

# 4. Create a Action Button
if st.button("Send Message"):
    if user_query.strip() == "":
        st.warning("Please enter a question first!")
    else:
        # Show a nice loading spinner while fetching the response
        with st.spinner("Gemini is thinking..."):
            try:
                # 5. Call the API
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=user_query
                )
                
                # 6. Display the Output in a nice visual box
                st.subheader("Response:")
                st.success(response.text)
                
            except Exception as e:
                st.error(f"An error occurred: {e}")