import html
import re
import httpx
import os
from dotenv import load_dotenv

load_dotenv()
def get_summary(q):
    """Fetches a short summary from Wikipedia based on the search term."""
    try:
        headers = {
            "User-Agent": "react_agent/1.0 (https://example.com; contact: your-email@example.com)"
        }
        response = httpx.get(
            "https://en.wikipedia.org/w/api.php",
            params={
                "action": "query",
                "list": "search",
                "srsearch": q,
                "format": "json"
            },
            headers=headers,
            timeout=10
        )
        response.raise_for_status()

        search_results = response.json().get("query", {}).get("search", [])
        if not search_results:
            return f"No Wikipedia results found for: {q}"

        raw_snippet = search_results[0]["snippet"]

        # Remove HTML tags
        clean_snippet = re.sub(r'<[^>]+>', '', raw_snippet)

        # Unescape HTML entities (e.g., &quot; → ", &amp; → &)
        text_snippet = html.unescape(clean_snippet)

        return text_snippet
    except Exception as e:
        return f"Error fetching summary: {str(e)}"

def quick_math(expr):
    """Evaluates a simple math expression and returns the result."""
    return eval(expr)

def fetch_todo():
    """Fetches a placeholder to-do item from a fake API."""
    url = "https://jsonplaceholder.typicode.com/todos/1"
    res = httpx.get(url, timeout=10)

    if res.status_code == 200:
        return res.json()
    else:
        return {"error": "could not fetch"}

class Chat:
    """Wrapper class for OpenRouter API"""

    def __init__(self, api_key, system="", model="mistralai/codestral-2508"):
        self.api_key = api_key
        self.model = model
        self.messages = []

        if system:
            self.messages.append({
                "role": "system",
                "content": system
            })

    def __call__(self, message):
        if message:
            self.messages.append({
                "role": "user",
                "content": message
            })

        response = httpx.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "messages": self.messages
            },
            timeout=60,
        )

        response.raise_for_status()

        result = response.json()["choices"][0]["message"]["content"]

        self.messages.append({
            "role": "assistant",
            "content": result
        })

        return result


class ReActAgent:
    """
    A ReAct (Reasoning and Acting) agent that can use tools to answer questions.
    
    The agent follows the ReAct pattern:
    1. Reason about the task
    2. Act by calling appropriate tools
    3. Observe the results
    4. Repeat until the task is complete
    """
    
    def __init__(self, api_key):
        self.memory = []
        self.max_steps = 10
        self._step = 0
        self.system_prompt = (
            "You are a helpful assistant with access only to these tools:\n"
            "- get_summary(query: str): to search Wikipedia\n"
            "- quick_math(expr: str): to evaluate a math expression\n"
            "- fetch_todo(): to get a sample todo\n"
            "If the request can be handled by a tool, respond with: Action: <tool_name>[<input>]\n"
            "For tools with no input, use empty brackets, e.g. Action: fetch_todo[]\n"
            "After receiving an Observation, respond with the final answer based on the tool result.\n"
            "If the request cannot be handled by any available tool, do not respond at all.\n"
        )
        
        self.chat = Chat(api_key, system=self.system_prompt)

    def __call__(self, message, _is_tool_step=False):
        """Process a user message and return a response, using tools if necessary."""
        self._step += 1
        if self._step > self.max_steps:
            return "Error: maximum number of tool steps reached."

        if message and not _is_tool_step:
            self.memory.append(f"User: {message}")

        full_input = "\n".join(self.memory)
        response = self.chat(full_input)

        tool_call = re.search(r'Action:\s*(\w+)\[(.*?)\]', response)
        if tool_call:
            self.memory.append(f"Assistant: {response}")
            tool_name, tool_arg = tool_call.groups()
            result = self.invoke_tool(tool_name, tool_arg.strip())

            self.memory.append(f"Observation: {result}")

            return self("", _is_tool_step=True)

        if _is_tool_step:
            self.memory.append(f"Assistant: {response}")
            self._step = 0
            return response

        self._rollback_turn(message)
        self._step = 0
        return None

    def _rollback_turn(self, message):
        """Remove the current turn from memory and chat history when no tool applies."""
        if message:
            self.memory.pop()

        if self.chat.messages and self.chat.messages[-1]["role"] == "assistant":
            self.chat.messages.pop()
        if self.chat.messages and self.chat.messages[-1]["role"] == "user":
            self.chat.messages.pop()

    def invoke_tool(self, name, arg):
        """Execute a tool with the given argument."""
        try:
            if name == "get_summary":
                return get_summary(arg)
            elif name == "quick_math":
                return quick_math(arg)
            elif name == "fetch_todo":
                return fetch_todo()
            else:
                return f"Unknown tool: {name}"
        except Exception as e:
            return f"Error executing {name}: {str(e)}"
def main():
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
    agent = ReActAgent(OPENROUTER_API_KEY)

    print("Welcome to the ReAct Agent! Type 'exit' to quit.")
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() == "exit":
            break
        result = agent(user_input)
        if result is not None:
            print(result)


if __name__ == "__main__":
    main()
