

def parse_ai_resp(messages: list) -> dict:
    ai_message = messages[-1]
    resp = ""
    for b in ai_message["content"]:
        if b.type == "text":
            resp += b.text

    ai_response = {"role": "assistant", "content": resp}

    return ai_response
