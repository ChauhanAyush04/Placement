import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from app.mcp_tools import placement_query

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SYSTEM_PROMPT = """
You are a placement assistant.

IMPORTANT RULES:
- For ANY question related to companies, roles, skills, or eligibility,
  you MUST use the placement_query tool.
- Do NOT answer from general knowledge if placement data exists.
- Always return results based on database output.
"""

def chat_with_user(user_message: str) -> dict:
    """
    Handles one chat turn.
    Returns structured JSON for frontend.
    """

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message}
    ]

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=[
            {
                "type": "function",
                "function": {
                    "name": "placement_query",
                    "description": "Placement database query tool",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "skills": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "cgpa": {"type": "number"},
                            "role": {"type": "string"},
                            "company": {"type": "string"}
                        }
                    }
                }
            }
        ],
        tool_choice="auto"
    )

    msg = response.choices[0].message

    if msg.tool_calls:
        tool_call = msg.tool_calls[0]
        args = json.loads(tool_call.function.arguments)

        tool_result = placement_query(**args)

        return {
            "type": "placement_result",
            "data": tool_result
        }

    return {
        "type": "text",
        "data": msg.content
    }
