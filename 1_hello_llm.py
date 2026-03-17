import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load environment variables from .env file
load_dotenv()

# Initialize the Gemini client
# It automatically picks up GEMINI_API_KEY from the environment
client = genai.Client()

def main():
    print("Welcome to your first Agentic AI script!")
    
    # We'll use the gemini-2.5-flash model as it's fast and efficient
    model_id = "gemini-2.5-flash"
    
    prompt = "Hello! Please reply with a short, friendly greeting to someone learning about Agentic AI."
    
    print(f"\nSending prompt to Gemini: '{prompt}'")
    print("Waiting for response...\n")
    
    # Send the request to generating content
    response = client.models.generate_content(
        model=model_id,
        contents=prompt
    )
    
    print("Gemini says:")
    print("-" * 40)
    print(response.text)
    print("-" * 40)
    
if __name__ == "__main__":
    main()
