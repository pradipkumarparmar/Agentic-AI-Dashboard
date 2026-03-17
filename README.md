# 🤖 Agentic AI from Scratch

An educational journey from a simple "Hello World" LLM script to a premium, tool-enabled AI Agent dashboard.

---

## 🌟 Quick Start
To see the final result:
1. Ensure your `.env` has a valid `GEMINI_API_KEY`.
2. Activate your environment: `.\venv\Scripts\activate`
3. Start the server: `python api.py`
4. Visit: [http://127.0.0.1:8000/static/index.html](http://127.0.0.1:8000/static/index.html)

---

## 🛤️ The 5-Step Journey

### Step 1: Just the Brain 🧠
*File: `1_hello_llm.py`*  
We started by simply connecting to Gemini. No tools, no complex logic—just sending a text prompt and getting a reply.

### Step 2: Giving it Hands 🛠️
*File: `2_tool_calling.py`*  
We taught the AI that it can use Python functions. We defined a `get_current_weather` tool and showed the AI how to "ask" for it.

### Step 3: Teaching it to Think 🔁
*File: `3_react_agent.py`*  
We built a **ReAct loop** manually. The AI now thinks in a cycle: **Thought** (What do I need?), **Action** (Call a tool), **Observation** (Look at the result), and **Answer** (Provide the final response).

### Step 4: Leveling Up with Frameworks 📦
*File: `4_framework_agent.py`*  
Instead of writing complex loops ourselves, we used `smolagents`. This let us add powerful tools like **Web Search** in just a few lines of code.

### Step 5: The Agent Dashboard 🎨
*Files: `api.py` & `frontend/`*  
We built a full-stack app! A **FastAPI** backend runs the agent, and a **Premium Web UI** (Glassmorphism design) allows you to chat with it in your browser.

---

## 🛠️ Tech Stack
- **AI Engine:** Google Gemini (via `google-genai`)
- **Agent Logic:** `smolagents` (Framework)
- **Backend:** FastAPI (Python)
- **Frontend:** HTML5, CSS3 (Custom Glassmorphism), Vanilla JavaScript

---
*Created with ❤️ to learn the power of Agentic AI.*
