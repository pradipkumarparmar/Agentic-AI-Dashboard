import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client()

# 1. Define our tool (a regular Python function)
# The docstring and type hints are CRITICAL here. 
# Gemini reads the docstring to understand what the tool does and when to use it.
def get_current_weather(location: str) -> str:
    """Gets the current weather for a given location.
    
    Args:
        location: The city and state/country, e.g., "San Francisco, CA" or "Paris, France".
        
    Returns:
        A string describing the weather.
    """
    print(f"\n[TOOL CALLED] get_current_weather called with location: '{location}'")
    
    # In a real app, you would call a weather API here.
    # We will simulate a response for demonstration purposes.
    if "paris" in location.lower():
        return "It is currently 15°C and raining in Paris."
    elif "tokyo" in location.lower():
        return "It is currently 22°C and sunny in Tokyo."
    else:
        return f"It is 20°C and partly cloudy in {location}."

def main():
    print("--- Module 2: Tool Calling ---")
    model_id = "gemini-2.5-flash"
    
    # The user asks a question that requires real-time information.
    # An LLM can't browse the live internet by default, so it needs a tool!
    prompt = "What is the weather like in Tokyo right now?"
    
    print(f"\nUSER PROMPT: '{prompt}'")
    
    # 2. Tell Gemini about the tool
    # We pass our Python function in the `tools` list.
    response = client.models.generate_content(
        model=model_id,
        contents=prompt,
        config=types.GenerateContentConfig(
            tools=[get_current_weather],
            temperature=0, # Low temperature for more deterministic tool calling
        )
    )
    
    # 3. Check what Gemini decided to do
    print("\n--- Gemini's Initial Response ---")
    
    # Did Gemini ask us to call a tool?
    if response.function_calls:
        for function_call in response.function_calls:
            print(f"Gemini requested to call function: '{function_call.name}'")
            print(f"With arguments: {function_call.args}")
            
            # 4. Execute the tool on Gemini's behalf
            if function_call.name == "get_current_weather":
                # Extract the argument Gemini provided
                location_arg = function_call.args["location"]
                
                # Run our actual Python function
                tool_result = get_current_weather(location_arg)
                print(f"[TOOL RESULT] {tool_result}")
                
                print("\n--- Sending Result Back to Gemini ---")
                
                # 5. Send the result BACK to Gemini so it can answer the user
                # We have to provide the original context AND the tool result
                final_response = client.models.generate_content(
                    model=model_id,
                    contents=[
                        prompt, # The original prompt
                        response.candidates[0].content,       # Gemini's request to call the tool
                        types.Part.from_function_response(    # The result of the tool
                            name=function_call.name,
                            response={"result": tool_result}
                        )
                    ],
                    config=types.GenerateContentConfig(
                        tools=[get_current_weather],
                    )
                )
                
                print("\n--- Gemini's Final Answer ---")
                print(final_response.text)
                print("-" * 40)
    else:
        # If Gemini didn't need a tool, it just answers directly
        print("Gemini answered directly without using a tool:")
        print(response.text)

if __name__ == "__main__":
    main()
