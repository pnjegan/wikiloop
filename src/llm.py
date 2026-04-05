"""
WikiLoop — llm.py
═══════════════════════════════════════════════════════════════════════════════
PURPOSE:
    The swappable LLM interface. Every module imports llm.py.
    No module imports the Anthropic SDK directly.
    When the community wants Gemini or Ollama support, they change ONE file.

WHY THIS EXISTS:
    Provider lock-in is a community adoption killer.
    By wrapping everything behind three functions, the entire provider
    can be swapped without touching any other module.

WHAT CALLS THIS:
    compile.py, index.py, score.py, heal.py, curate.py,
    question.py, output.py

WHAT THIS CALLS:
    Anthropic SDK (default). Swappable via wiki.config.json → llm_provider.

CONTRACT (never change these signatures):
    complete(prompt, system) -> str
    rate_confidence(question, context_list) -> float   (0.0 to 1.0)
    cross_reference(wiki, source, prompt) -> dict

BUILD NOTES FOR CLAUDE CODE:
    - Load ANTHROPIC_API_KEY from .env
    - Use model from wiki.config.json → llm_model
    - Default: claude-sonnet-4-20250514
    - Add basic retry logic (3 attempts, exponential backoff)
    - Log every call to logs/llm.log with timestamp, tokens used, cost estimate
    - rate_confidence must return float between 0.0 and 1.0 — clamp if needed
    - cross_reference returns: {"contradictions": [], "missing_claims": [], "stale": []}
═══════════════════════════════════════════════════════════════════════════════
"""

import os
import json
import time
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from dotenv import load_dotenv
import httpx

load_dotenv(Path(__file__).resolve().parent.parent / '.env')

# ── Config ────────────────────────────────────────────────────────────────────
_ROOT = Path(__file__).resolve().parent.parent
_CONFIG_PATH = _ROOT / 'wiki.config.json'
_LOG_DIR = _ROOT / 'logs'
_LOG_DIR.mkdir(exist_ok=True)

with open(_CONFIG_PATH) as f:
    _config = json.load(f)

_MODEL = _config.get('llm_model', 'claude-sonnet-4-20250514')
_MAX_RETRIES = 3

# ── Logger ────────────────────────────────────────────────────────────────────
_logger = logging.getLogger('wikiloop.llm')
_logger.setLevel(logging.DEBUG)
if not _logger.handlers:
    _fh = RotatingFileHandler(_LOG_DIR / 'llm.log', maxBytes=1_000_000, backupCount=3)
    _fh.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
    _logger.addHandler(_fh)

# ── Provider setup ────────────────────────────────────────────────────────────
_api_key = os.getenv('ANTHROPIC_API_KEY', '')
_USE_OPENROUTER = _api_key.startswith('sk-or-')

def _to_openrouter_model(model: str) -> str:
    """Map Anthropic model ID to OpenRouter model ID."""
    # Strip date suffix (e.g. claude-sonnet-4-20250514 -> claude-sonnet-4)
    parts = model.split('-')
    # Find where the date suffix starts (8-digit number)
    for i, part in enumerate(parts):
        if len(part) == 8 and part.isdigit():
            return 'anthropic/' + '-'.join(parts[:i])
    return 'anthropic/' + model

if _USE_OPENROUTER:
    _BASE_URL = 'https://openrouter.ai/api/v1/chat/completions'
    _HEADERS = {'Authorization': f'Bearer {_api_key}', 'Content-Type': 'application/json'}
    _API_MODEL = _to_openrouter_model(_MODEL)
else:
    _BASE_URL = 'https://api.anthropic.com/v1/messages'
    _HEADERS = {'x-api-key': _api_key, 'anthropic-version': '2023-06-01', 'Content-Type': 'application/json'}
    _API_MODEL = _MODEL

# Cost estimates per 1M tokens (claude-sonnet-4-20250514)
_INPUT_COST_PER_M = 3.0
_OUTPUT_COST_PER_M = 15.0

_http = httpx.Client(timeout=120)


def _call_api(prompt: str, system: str = '', max_tokens: int = 4096) -> dict:
    """Low-level API call with retry and logging. Returns raw response."""
    last_err = None
    for attempt in range(1, _MAX_RETRIES + 1):
        try:
            if _USE_OPENROUTER:
                messages = []
                if system:
                    messages.append({'role': 'system', 'content': system})
                messages.append({'role': 'user', 'content': prompt})
                body = {'model': _API_MODEL, 'max_tokens': max_tokens, 'messages': messages}
                resp = _http.post(_BASE_URL, headers=_HEADERS, json=body)
                if resp.status_code != 200:
                    raise Exception(f"OpenRouter {resp.status_code}: {resp.text}")
                data = resp.json()
                text = data['choices'][0]['message']['content']
                usage = data.get('usage', {})
                input_tokens = usage.get('prompt_tokens', 0)
                output_tokens = usage.get('completion_tokens', 0)
            else:
                body = {
                    'model': _API_MODEL,
                    'max_tokens': max_tokens,
                    'messages': [{'role': 'user', 'content': prompt}],
                }
                if system:
                    body['system'] = system
                resp = _http.post(_BASE_URL, headers=_HEADERS, json=body)
                resp.raise_for_status()
                data = resp.json()
                text = data['content'][0]['text']
                input_tokens = data['usage']['input_tokens']
                output_tokens = data['usage']['output_tokens']

            cost = (input_tokens * _INPUT_COST_PER_M + output_tokens * _OUTPUT_COST_PER_M) / 1_000_000
            _logger.info(
                'model=%s | in=%d | out=%d | cost=$%.4f | attempt=%d',
                _API_MODEL, input_tokens, output_tokens, cost, attempt,
            )
            return {
                'text': text,
                'input_tokens': input_tokens,
                'output_tokens': output_tokens,
                'cost': cost,
            }
        except Exception as e:
            last_err = e
            _logger.warning('attempt %d failed: %s', attempt, e)
            # Don't retry credit exhaustion (402) — fail fast
            if '402' in str(e):
                _logger.error('credit exhaustion (402) — not retrying')
                raise
            if attempt < _MAX_RETRIES:
                time.sleep(2 ** attempt)
    raise last_err


def complete(prompt: str, system: str = '', max_tokens: int = 4096) -> str:
    """Call LLM and return text response."""
    result = _call_api(prompt, system, max_tokens=max_tokens)
    return result['text']


def rate_confidence(question: str, context: list[str]) -> float:
    """Rate how confidently the wiki can answer a question. Returns 0.0-1.0."""
    context_block = '\n---\n'.join(context)
    prompt = (
        f"Given this question:\n{question}\n\n"
        f"And this context:\n{context_block}\n\n"
        "Rate your confidence that the context can fully answer the question. "
        "Respond with ONLY a single number between 0.0 and 1.0, nothing else."
    )
    result = _call_api(prompt, max_tokens=16)
    try:
        score = float(result['text'].strip())
    except ValueError:
        score = 0.5
    return max(0.0, min(1.0, score))


def cross_reference(wiki: str, source: str, prompt: str) -> dict:
    """Cross-reference a wiki article against its source document."""
    full_prompt = (
        f"{prompt}\n\n"
        f"Wiki article:\n{wiki}\n\n"
        f"Source document:\n{source}\n\n"
        "Respond with ONLY valid JSON in this exact format:\n"
        '{"contradictions": [...], "missing_claims": [...], "stale": [...]}\n'
        "Each array should contain short string descriptions. Use empty arrays if none found."
    )
    result = _call_api(full_prompt, max_tokens=2048)
    text = result['text'].strip()
    # Extract JSON from possible markdown code block
    if text.startswith('```'):
        lines = text.split('\n')
        text = '\n'.join(lines[1:-1])
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        parsed = {"contradictions": [], "missing_claims": [], "stale": []}
    # Ensure required keys
    for key in ("contradictions", "missing_claims", "stale"):
        if key not in parsed:
            parsed[key] = []
    return parsed
