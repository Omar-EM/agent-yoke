import functools
from pathlib import Path

SKIP_DIRS = [
    "__pycache__",
    ".venv",
    ".git",
]
WORKSPACE = Path.cwd().resolve()


def safe_path(path: str) -> Path:
    p = Path(path).resolve()
    if not p.is_relative_to(WORKSPACE) or p.name.startswith(".env"):
        raise PermissionError(f"access to {path} is not allowed")

    return p


def need_permission(tool):
    @functools.wraps(tool)
    def wrapped(*a, **kw):
        i = input(f"Allow the exec of tool {tool.__name__}? (y/N): ")
        if i.lower() != "y":
            raise PermissionError("the user declined the usage of this tool")

        return tool(*a, **kw)

    return wrapped


def read_file(fpath: str):
    path = safe_path(fpath)
    return path.read_text()


def list_files(path: str) -> str:
    dir_path = safe_path(path)
    if not dir_path.exists() or not dir_path.is_dir():
        raise NotADirectoryError(
            f"the path `{path}` you're trying to list does not exist."
        )

    out = ""
    for root, dirs, files in dir_path.walk():
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            out += str(root / f) + "\n"

    return out


@need_permission
def edit_file(fpath: str, old_str: str, new_str: str) -> str:
    path = safe_path(fpath)
    content = path.read_text()
    count = content.count(old_str)
    if count != 1:
        raise ValueError(f"old_str must appear exactly once, found {count}")
    path.write_text(content.replace(old_str, new_str))
    return "File edited successfully"


@need_permission
def write_file(fpath: str, content: str) -> str:
    path = safe_path(fpath)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)

    return f"Wrote {len(content)} characters to {fpath}"


TOOLS_REGISTRY = {
    "read_file": read_file,
    "list_files": list_files,
    "edit_file": edit_file,
    "write_file": write_file
}

TOOLS_SCHEMAS = [
    {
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
    },
    {
        "name": "list_files",
        "description": (
            "Recursively list all files under a directory, one path per line. "
            "Use this to discover which files exist before reading or editing them. "
            "Skips __pycache__, .venv and .git. "
            "Raise an Exception if the path provided does not exist."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Directory to list, absolute or relative to the current working directory. Use '.' for the current directory.",
                }
            },
            "required": ["path"],
        },
    },
    {
        "name": "edit_file",
        "description": (
            "Edit an existing text file by replacing old_str with new_str. "
            "`old_str` must appear exactly once, so include enough surrounding text to make it unique. "
            "This tool cannot create new files. "
            "If the file or old_str is not found, an error message is returned instead."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "fpath": {
                    "type": "string",
                    "description": "Path to the file, absolute or relative to the current working directory.",
                },
                "old_str": {
                    "type": "string",
                    "description": "Exact text to replace, including whitespace and indentation. Must not be empty.",
                },
                "new_str": {
                    "type": "string",
                    "description": "Text to put in its place.",
                },
            },
            "required": ["fpath", "old_str", "new_str"],
        },
    },
    {
        "name": "write_file",
        "description": (
            "Create a text file, or replace the whole content of an existing one. "
            "Missing parent directories are created. "
            "To change part of an existing file, use edit_file instead."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "fpath": {
                    "type": "string",
                    "description": "Path to the file, absolute or relative to the current working directory.",
                },
                "content": {
                    "type": "string",
                    "description": "The complete content of the file.",
                },
            },
            "required": ["fpath", "content"],
        },
    },
]


def execute_tool(tool_name: str, tool_args: dict, tool_use_id: str) -> dict:
    """execute the tool `tool_name` with the `tool_args`"""

    print(
        "[DEBUG] calling tool ",
        tool_name,
        " with args: ",
        tool_args,
        " with id: ",
        tool_use_id,
    )

    result = {"type": "tool_result", "tool_use_id": tool_use_id}
    try:
        result["content"] = TOOLS_REGISTRY[tool_name](**tool_args)
    except Exception as e:
        result["content"] = f"{type(e).__name__}: {e}"
        result["is_error"] = True

    return result
