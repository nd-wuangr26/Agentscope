import asyncio
import os
import inspect
import json
from typing import Any, AsyncGenerator
from pydantic import BaseModel, Field
from agentscope.agent import ReActAgent
from agentscope.formatter import OpenAIChatFormatter
from agentscope.memory import InMemoryMemory
from agentscope.message import Msg, TextBlock, ToolUseBlock
from agentscope.model import OpenAIChatModel
from agentscope.tool import ToolResponse, Toolkit, execute_python_code
from dotenv import load_dotenv
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

import re


def _looks_like_math_query(text: str) -> bool:
    """Simple heuristic to decide if a query is math-related.

    This checks for math keywords, presence of equations/operators or words like "calculate"/"solve".
    It's intentionally conservative and can be overridden by explicit prefixes.
    """
    if not text:
        return False
    t = text.lower()
    # explicit math prefix
    if t.startswith("math:") or t.startswith("agent2:"):
        return True
    # common math/compute words
    math_tokens = [
        "calculate",
        "compute",
        "solve",
        "evaluate",
        "integral",
        "derivative",
        "equation",
        "sum",
        "product",
        "mean",
        "median",
        "variance",
        "sqrt",
        "log",
        "sin",
        "cos",
        "tan",
    ]
    for tok in math_tokens:
        if tok in t:
            return True
    # presence of digits combined with math operators or =
    if re.search(r"[0-9].*[-+*/^=]", text) or re.search(r"[-+*/^].*\d", text):
        return True
    return False


class Manager:
    """Manager that decides which agent should handle a user query and forwards it.

    Routing rules (in priority):
    - If user prefixes the message with 'agent1:' or 'assistant:' -> send to agent1
    - If user prefixes with 'agent2:' or 'math:' -> send to agent2
    - Otherwise, use a simple heuristic that detects math-related content and routes to agent2.
    """
    def __init__(self, agent_general: ReActAgent, agent_math: ReActAgent):
        self.agent_general = agent_general
        self.agent_math = agent_math

    async def decide(self, content: str):
        if not content:
            return "agent1", content
        lower = content.strip().lower()
        if lower.startswith("agent1:") or lower.startswith("assistant:"):
            return "agent1", content.split(":", 1)[1].strip()
        if lower.startswith("agent2:") or lower.startswith("math:"):
            return "agent2", content.split(":", 1)[1].strip()
        if _looks_like_math_query(content):
            return "agent2", content
        return "agent1", content

    async def handle(self, content: str):
        target, routed = await self.decide(content)
        msg = Msg(name="User", content=routed, role="user")
        if target == "agent2":
            response = await self.agent_math(msg)
            # annotate response with routing info
            response.content = f"[Routed to MathBot]\n" + response.content
            return response
        else:
            response = await self.agent_general(msg)
            response.content = f"[Routed to Assistant]\n" + response.content
            return response

async def main():
    # Create an agent - no global init needed!
    agent = ReActAgent(
        name="Assistant",
        sys_prompt="You are a helpful assistant.",
        model=OpenAIChatModel(
            model_name="gpt-3.5-turbo",
            api_key=OPENAI_API_KEY,
        ),
        formatter=OpenAIChatFormatter(),
        memory=InMemoryMemory(),
    )
    # Create toolkit and add Python execution
    toolkit = Toolkit()
    toolkit.register_tool_function(execute_python_code)
    # Create agent with tools
    agent_2 = ReActAgent(
        name="MathBot",
        sys_prompt="You are a math assistant. Use Python to solve problems ",
        model=OpenAIChatModel(
            model_name="gpt-3.5-turbo",
            api_key=OPENAI_API_KEY,
        ),
        formatter=OpenAIChatFormatter(),
        toolkit=toolkit,
        memory=InMemoryMemory(),
    )

    # Create the routing manager
    manager = Manager(agent_general=agent, agent_math=agent_2)

    # Instructions for routing
    print("Enter a question. Prefix with 'math:' or 'agent2:' to force MathBot, or 'agent1:' to force Assistant.")
    content = input("This question: ")
    print("User: ", content)
    # Let manager decide and forward the query
    response = await manager.handle(content)
    print(response.content)
    
if __name__ == "__main__":
    asyncio.run(main())