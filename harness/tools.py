
def read_file(fpath: str):
    try:
        with open(fpath, 'r') as file:
            return file.read()
    except Exception as e:
        return str(e)


TOOLS_REGISTRY = {"read_file": read_file}

TOOLS_SCHEMAS = [{
    "name": "read_file",
    "description": (
        "Read a text file from the local filesystem and return its full contents. "
        "Use this when you need to see what is inside a file. "
        "If the file cannot be read, the error message is returned instead."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "fpath": {
                "type": "string",
                "description": "Path to the file, absolute or relative to the current working directory.",
            }
        },
        "required": ["fpath"],
    },
}]

def execute_tool(tool_name: str, tool_args: dict, tool_use_id: str) -> dict:
    """execute the tool `tool_name` with the `tool_args`"""

    print("[DEBUG] calling tool ", tool_name, " with args: ", tool_args, " with id: ", tool_use_id)

    result = {"type": "tool_result", "tool_use_id": tool_use_id}
    try:
        result["content"] = TOOLS_REGISTRY[tool_name](**tool_args)
    except KeyError:
        result["content"] = f"ERROR: Tool {tool_name} not found in registry"
        result["is_error"] = True

    print("[DEBUG] EXECUTE TOOL OUTPUT: ", result)
    return result
