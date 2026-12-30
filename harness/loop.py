import anthropic
from anthropic.types.message import Message

from .prompts import SYSTEM_PROMPT
from .tools import TOOLS_SCHEMAS, execute_tool

MAX_TOKENS = 8000
client = anthropic.Anthropic()


def call_model(
    model: str, messages: list, tools_schemas: list[dict] = TOOLS_SCHEMAS
) -> Message:
    return client.messages.create(
        model=model,
        max_tokens=MAX_TOKENS,
        system=SYSTEM_PROMPT,
        messages=messages,
        tools=tools_schemas,
    )


# Exactly 1 place where the model is called
def run_turn(model: str, messages: list, max_iterations: int = 10) -> str:
    turn_start = len(messages)-1        # index of the user's message
    for _ in range(max_iterations):
        resp = call_model(model, messages)

        # When refusal by the anthropic API, clean the msg history to avoid 
        # hitting refusals for other requests
        # TODO: IF A TOOL_USE req run in this turn and a file has been modified, 
        # we will remove the tool_use request without ROLL BACKING THE FILE
        if resp.stop_reason == "refusal":
            del messages[turn_start:]      # Remove the user req. responsible for this refusal
            return f"[refused: {resp.stop_details.category or 'unspecified'}]"

        messages.append({"role": "assistant", "content": resp.content})

        if resp.stop_reason != "tool_use":
            text = "".join(b.text for b in resp.content if b.type == "text")
            if resp.stop_reason == "end_turn":
                return text

            # Avoid situations where a tc is requested but can't be answred (e.g max_tokens)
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
