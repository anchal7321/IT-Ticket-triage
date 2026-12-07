"""Thin wrapper around the Claude API.

- Forces a JSON answer through a tool call, so every response parses.
- Caches every response on disk (data/llm_cache.jsonl): re-running costs nothing.
- `mock=True` returns a fake answer without calling the API (for testing the pipeline).
"""
import hashlib
import json
import os
import threading
import time

from config import CACHE

NO_FORCED_TOOL = ("claude-sonnet-5-5", "claude-opus-5-5")   # forced tool_choice returns a 400 on these
_lock = threading.Lock()
_cache = None


def _load_cache():
    global _cache
    if _cache is None:
        _cache = {}
        if CACHE.exists():
            for line in CACHE.read_text().splitlines():
                if line.strip():
                    row = json.loads(line)
                    _cache[row["key"]] = row["value"]
    return _cache


def _save(key, value):
    with _lock:
        _cache[key] = value
        with CACHE.open("a") as f:
            f.write(json.dumps({"key": key, "value": value}) + "\n")


def call_tool(model, system, user, tool, mock_fn=None, mock=False):
    """Ask Claude and force it to answer by calling `tool`. Returns the tool input dict."""
    if mock:
        return mock_fn()
    key = hashlib.sha256(json.dumps([model, system, user, tool], sort_keys=True).encode()).hexdigest()
    cache = _load_cache()
    if key in cache:
        return cache[key]

    import anthropic
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
    if model.startswith(NO_FORCED_TOOL):
        # These models reject a forced tool_choice: let the model choose (it is told to call the
        # tool), keep arguments schema-valid with strict, think briefly (low effort), allow room.
        tool = {**tool, "strict": True,
                "input_schema": {**tool["input_schema"], "additionalProperties": False}}
        extra = dict(tool_choice={"type": "auto"}, output_config={"effort": "low"}, max_tokens=4000)
    else:
        extra = dict(tool_choice={"type": "tool", "name": tool["name"]}, max_tokens=600)
    for attempt in range(6):
        try:
            resp = client.messages.create(
                model=model,
                # Long, identical system prompt (team scopes) is cached -> cheaper and faster.
                system=[{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
                tools=[tool],
                messages=[{"role": "user", "content": user}],
                **extra,
            )
            out = next(b.input for b in resp.content if b.type == "tool_use")
            _save(key, out)
            return out
        except Exception as e:  # rate limits / overload -> back off and retry
            wait = 2 ** attempt
            print(f"  API error ({type(e).__name__}): retrying in {wait}s")
            time.sleep(wait)
    raise RuntimeError("Claude API failed 6 times in a row; check your key and credit.")
