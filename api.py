import os
import io
import contextlib
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from dotenv import load_dotenv

from smolagents import Tool, ToolCallingAgent, DuckDuckGoSearchTool, LiteLLMModel

# Load API keys
load_dotenv()

app = FastAPI(title="Agentic Studio API")

# Enable CORS so our frontend can talk to our backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow any origin for local dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve the frontend files
app.mount("/static", StaticFiles(directory="frontend"), name="static")

# 1. Define Tools (same as Module 4)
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
        if "paris" in location.lower():
            return "15°C and raining"
        elif "tokyo" in location.lower():
            return "22°C and sunny"
        else:
            return f"20°C and partly cloudy in {location}"

# 2. Initialize the Agent globally
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError("GEMINI_API_KEY not found in .env")

model = LiteLLMModel(model_id="gemini/gemini-2.5-flash", api_key=api_key)
weather_tool = WeatherTool()
search_tool = DuckDuckGoSearchTool()

agent = ToolCallingAgent(
    tools=[weather_tool, search_tool], 
    model=model
)

# 3. Define the Request/Response schemas
class ChatRequest(BaseModel):
    prompt: str

class ChatResponse(BaseModel):
    result: str
    thoughts: list[str] = []

# 4. Create the API Endpoint
@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        # smolagents prints thoughts to stdout by default.
        # We need to capture that output so we can send it to the frontend!
        captured_output = io.StringIO()
        
        with contextlib.redirect_stdout(captured_output):
            # Run the agent synchronously
            final_result = agent.run(request.prompt)
        
        # Parse the captured output to extract the "Thoughts"
        stdout_text = captured_output.getvalue()
        
        # Clean up the output to make it nice for the frontend
        # (This is a simplified parser - robust apps might use a custom logger)
        thoughts = []
        for line in stdout_text.split('\n'):
            line = line.strip()
            # We want to show the tool calls and execution steps
            if line.startswith("Calling tool:") or line.startswith("Observations:"):
                thoughts.append(line)
        
        return ChatResponse(
            result=str(final_result),
            thoughts=thoughts
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    # Start the server if script is run directly
    uvicorn.run("api:app", host="127.0.0.1", port=8000, reload=True)
