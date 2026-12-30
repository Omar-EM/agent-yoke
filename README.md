# harness

A minimal agent harness built directly on the Anthropic Python SDK, to show how tool use works without a framework. It is a terminal chat where the model can list, read and edit files in your project.

## Setup

Requires Python 3.13+, [uv](https://docs.astral.sh/uv/) and an Anthropic API key.

```bash
uv sync
echo "ANTHROPIC_API_KEY=your-key" > .env
```

## Run

```bash
uv run dotenv run python main.py
```

```text
User> What dependencies are listed in pyproject.toml?
[DEBUG] calling tool  read_file  with args:  {'fpath': 'pyproject.toml'}  with id:  toolu_...
AI> The project depends on anthropic and python-dotenv.
```

The output above is illustrative. Type `q`, `quit` or `exit` to leave.

## Tools

| Tool | What it does | Asks for confirmation |
| --- | --- | --- |
| `list_files` | Lists files under a directory, skipping `__pycache__`, `.venv` and `.git` | No |
| `read_file` | Returns the contents of a text file | No |
| `edit_file` | Replaces a string that appears exactly once in an existing file | Yes (`y/N`) |

### Guardrails

- Tools only accept paths inside the directory you started the program from.
- `read_file` and `edit_file` refuse files whose name starts with `.env`.
- A tool that fails, or that you decline, returns an error result to the model, and the loop continues.

## How the loop works

1. `main.py` adds your message to the history and calls `run_turn`.
2. `run_turn` calls the model and appends the response to the history.
3. If `stop_reason` is `tool_use`, it runs each requested tool, appends all the `tool_result` blocks in one user message and calls the model again.
4. If `stop_reason` is `end_turn`, it returns the response text.
5. Any other stop reason returns the text followed by `[stopped: <reason>]`.

A turn makes at most 10 model calls (`max_iterations`).

The SDK retries rate limits, server errors and connection errors itself, twice by default.

## Layout

| Path | Contents |
| --- | --- |
| `main.py` | Chat prompt and model choice |
| `harness/loop.py` | Model call and agent loop |
| `harness/prompts.py` | System prompt |
| `harness/tools.py` | Tool functions, guardrails, schemas and dispatch |
| `outputs/` | Sample API responses |

## Adding a tool

In `harness/tools.py`:

1. Write the function. Pass any path it receives through `safe_path`.
2. If it changes something, decorate it with `@need_permission`.
3. Add it to `TOOLS_REGISTRY`.
4. Add its schema to `TOOLS_SCHEMAS`. The name must match the registry key, and the property names must match the function's parameters.

## Limitations

- File contents read by the model are sent to the API. Only `.env*` files are blocked, so other secrets inside the directory are readable.
- If a response hits `max_tokens` during a tool call, the unanswered `tool_use` stays in the history and later requests fail. Restart the program.
- A refused exchange also stays in the history, so later requests may be refused too.
- API errors that remain after the SDK's retries are not caught and end the program.
- Text the model writes alongside a tool call is not shown.
- History is kept in memory only and grows with every turn.
