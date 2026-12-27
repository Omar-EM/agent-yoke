from harness.loop import tool_loop, call_model
from harness.utils import is_tool_use_block, is_assistant_resp, parse_assistant_resp 


messages = []

while True:
    user_input = input("User> ")
    messages.append({"role": "user", "content": user_input})
    resp = call_model("claude-haiku-5-5", messages)
    if is_tool_use_block(resp.stop_reason):
        resp = tool_loop(messages)
    elif is_assistant_resp(resp.stop_reason):
        resp = parse_assistant_resp(resp.content)

    messages.append({"role": "assistant", "content": resp})

    print(f"AI> {resp}")

