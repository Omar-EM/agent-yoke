import anthropic
from anthropic.types.message import Message

from .tools import TOOLS_SCHEMAS, execute_tool


client = anthropic.Anthropic()
messages = []

def call_model(model: str, messages: list, tools_schemas: list[dict]=TOOLS_SCHEMAS) -> Message:
    return client.messages.create(
        model=model,
        max_tokens=8000,
        messages=messages,
        tools=tools_schemas
    )

def tool_loop(messages: list) -> str:
    resp = call_model("claude-haiku-5-5", messages)

    while resp.stop_reason == "tool_use":
        # keep the assistant turn that requested the tools
        messages.append({"role": "assistant", "content": resp.content})

        # all results of that turn go together in one user message
        results = [
            execute_tool(block.name, block.input, block.id)
            for block in resp.content
            if block.type == "tool_use"
        ]
        messages.append({"role": "user", "content": results})

        resp = call_model("claude-haiku-5-5", messages)

    # the caller appends the final answer to messages
    return "".join(b.text for b in resp.content if b.type == "text")
