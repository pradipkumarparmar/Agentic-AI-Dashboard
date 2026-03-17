import os
from dotenv import load_dotenv

# We need to import the specific tools and agents from smolagents
from smolagents import Tool, ToolCallingAgent, DuckDuckGoSearchTool, LiteLLMModel

load_dotenv()

# --- 1. How Frameworks Handle Custom Tools ---
# In smolagents, we wrap our function in a class that inherits from `Tool`.
# We give it a name, a description (this is what the LLM reads!), and define the inputs.
class WeatherTool(Tool):
    name = "get_current_weather"
    description = "Gets the current weather for a given location."
    inputs = {
        "location": {
            "type": "string", 
            "description": "The city and state/country, e.g., 'San Francisco, CA' or 'Paris, France'."
        }
    }
    output_type = "string"

    def forward(self, location: str) -> str:
        """This is the actual code that runs when the tool is called."""
        print(f"  [Custom Tool] get_current_weather('{location}') called!")
        if "paris" in location.lower():
            return "15°C and raining"
        elif "tokyo" in location.lower():
            return "22°C and sunny"
        else:
            return f"20°C and partly cloudy in {location}"

def main():
    print("Welcome to Module 4: Frameworks (smolagents)!")
    
    # Check that we have our API Key
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY not found in .env")
        return

    # --- 2. Setup the LLM ---
    # smolagents uses 'LiteLLM' under the hood to support many models easily.
    # We specify we want to use Gemini.
    model = LiteLLMModel(
        model_id="gemini/gemini-2.5-flash", 
        api_key=api_key,
        # api_base is sometimes required by LiteLLM depending on the version, 
        # but we can usually let LiteLLM figure it out from the api_key.
        # It requires the 'google-genai' provider which we installed.
    )

    # --- 3. Setup Tools ---
    # We use our custom weather tool PLUS a powerful built-in tool: Web Search!
    weather_tool = WeatherTool()
    search_tool = DuckDuckGoSearchTool()

    # --- 4. The Agent ---
    # In 3_react_agent.py, this took ~50 lines of while-loops and if-statements.
    # In a framework, it takes 1 line.
    print("\nInitializing ToolCallingAgent...")
    agent = ToolCallingAgent(
        tools=[weather_tool, search_tool], 
        model=model
    )

    # Let's test it with something our manual agent could never do: 
    # Look up real-time information on the internet!
    prompt = "What is the weather like in Tokyo right now? Then, do a quick web search to tell me who won the Super Bowl in 2024."
    
    print(f"\n[USER PROMPT] {prompt}")
    print("\n--- Agent Thinking Process (Powered by smolagents) ---")
    
    # Run the agent! smolagents will automatically print its thoughts to the console.
    result = agent.run(prompt)
    
    print("\n================ FINAL ANSWER ================\n")
    print(result)
    print("\n==============================================")

if __name__ == "__main__":
    main()
