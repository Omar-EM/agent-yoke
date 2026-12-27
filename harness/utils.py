from anthropic.types.content_block import ContentBlock


def is_assistant_resp(stop_reason: str) -> bool:
    return stop_reason == "end_turn" 

def is_tool_use_block(stop_reason: str) -> bool:
    return stop_reason == "tool_use" 

def parse_assistant_resp(resp_content: list[ContentBlock]) -> str:
    for b in resp_content:
        if b.type == "text":
            return b.text