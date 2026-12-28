import anthropic
from anthropic.types.message import Message

from .tools import TOOLS_SCHEMAS, execute_tool

MAX_TOKENS = 8000
client = anthropic.Anthropic()


def call_model(
    model: str, messages: list, tools_schemas: list[dict] = TOOLS_SCHEMAS
) -> Message:
    return client.messages.create(
        model=model, max_tokens=MAX_TOKENS, messages=messages, tools=tools_schemas
    )


# Exactly 1 place where the model is called
def run_turn(model: str, messages: list, max_iterations: int = 10) -> str:
    for _ in range(max_iterations):
        resp = call_model(model, messages)
        messages.append({"role": "assistant", "content": resp.content})

        if resp.stop_reason != "tool_use":
            text = "".join(b.text for b in resp.content if b.type == "text")
            if resp.stop_reason == "end_turn":
                return text

            # Avoid situations where a tc is requested but can't be answred
            # --> Permanent `messages` state corruption
            unanswred_tool_use = [
                {
                    "type": "tool_result",
                    "tool_use_id": b.id,
                    # TC not executed, because a half-cut TC might be dangerous
                    "content": f"Not executed: response stopped ({resp.stop_reason})",
                    "is_error": True
                }
                for b in resp.content
                if b.type == "tool_use"
            ]
            if unanswred_tool_use:
                messages.append({"role": "user", "content": unanswred_tool_use})

            return f"{text}\n[stopped: {resp.stop_reason}]"

        results = [
            execute_tool(b.name, b.input, b.id)
            for b in resp.content
            if b.type == "tool_use"
        ]

        messages.append({"role": "user", "content": results})

    return "[stopped: iteration limit]"
