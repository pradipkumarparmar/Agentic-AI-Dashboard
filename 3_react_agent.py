import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client()

# --- 1. Define Tools ---

def get_current_weather(location: str) -> str:
    """Gets the current weather for a given location.
    
    Args:
        location: The city and state/country, e.g., "San Francisco, CA" or "Paris, France".
        
    Returns:
        A string describing the weather.
    """
    print(f"  [Tool] get_current_weather('{location}')")
    if "paris" in location.lower():
        return "15°C and raining"
    elif "tokyo" in location.lower():
        return "22°C and sunny"
    else:
        return f"20°C and partly cloudy in {location}"

def calculate(expression: str) -> str:
    """Evaluates a mathematical expression and returns the result.
    
    Args:
        expression: A math expression like '15 * 6' or '(120 / 3) + 5'.
        
    Returns:
        The evaluated result as a string.
    """
    print(f"  [Tool] calculate('{expression}')")
    try:
        # A simple eval is okay for this controlled local demonstration
        result = str(eval(expression))
        return result
    except Exception as e:
        return f"Error evaluating: {e}"

# Add all our tools to a list
TOOLS = [get_current_weather, calculate]


# --- 2. The Agent Loop ---

def run_agent(prompt: str):
    print(f"\n[USER PROMPT] {prompt}")
    print("\n--- Agent Thinking Process ---")
    
    model_id = "gemini-2.5-flash"
    
    # We create a 'chat' session so Gemini remembers the history of the conversation 
    # (its previous thoughts, the tool results, etc.)
    chat = client.chats.create(
        model=model_id,
        config=types.GenerateContentConfig(
            tools=TOOLS,
            temperature=0, # Low temperature for more logical tool calling
        )
    )
    
    # Start the conversation with the user's prompt
    response = chat.send_message(prompt)
    
    step_count = 1
    max_steps = 10 # Safety limit so it doesn't loop forever
    
    # The Loop!
    while step_count <= max_steps:
        print(f"\nStep {step_count}:")
        
        # Did the agent decide to use a tool?
        if response.function_calls:
            for function_call in response.function_calls:
                func_name = function_call.name
                func_args = function_call.args
                
                print(f"-> Agent Decision: Use tool '{func_name}'")
                
                # Execute the tool
                if func_name == "get_current_weather":
                    tool_result = get_current_weather(func_args["location"])
                elif func_name == "calculate":
                    tool_result = calculate(func_args["expression"])
                else:
                    tool_result = "Tool not found."
                
                print(f"-> Tool Result: {tool_result}")
                
                # Send the result back to the agent in the same chat so it can keep thinking
                response = chat.send_message(
                    types.Part.from_function_response(
                        name=func_name,
                        response={"result": tool_result}
                    )
                )
                
        else:
            # If there are no function calls, the agent considers the task complete!
            print("-> Agent Decision: Task complete, provide final answer.")
            print("\n================ FINAL ANSWER ================\n")
            print(response.text)
            print("\n==============================================")
            break
            
        step_count += 1
        
    if step_count > max_steps:
        print("\n[ERROR] Agent reached maximum steps without completing the task.")


def main():
    print("Welcome to Module 3: The Agentic Loop (ReAct)!")
    print("This agent has two tools: a weather fetcher and a calculator.")
    
    # A complex prompt that requires multiple steps
    complex_prompt = "What is 15 multiplied by 6, and what is the weather in Paris?"
    
    run_agent(complex_prompt)

    # You can change the prompt here to test how the agent reacts!
    # try: "I am traveling to Tokyo. Can you tell me the weather there, and also calculate how many hours a 12 day trip is?"

if __name__ == "__main__":
    main()
