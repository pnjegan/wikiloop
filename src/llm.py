"""
WikiLoop — llm.py
═══════════════════════════════════════════════════════════════════════════════
PURPOSE:
    The swappable LLM interface. Every module imports llm.py.
    No module imports any AI SDK directly.
    Change wiki.config.json → llm.provider to switch providers.

SUPPORTED PROVIDERS:
    openrouter  — OpenAI-compatible API (default, cheapest multi-model access)
    groq        — OpenAI-compatible API (fast, free tier)
    openai      — OpenAI native API
    bedrock     — AWS Bedrock (uses boto3, IAM auth)
    vertexai    — Google Vertex AI (uses anthropic[vertex] SDK)

CONTRACT (never change these signatures):
    complete(prompt, system, max_tokens) -> str
    rate_confidence(question, context_list) -> float   (0.0 to 1.0)
    cross_reference(wiki, source, prompt) -> dict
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

_LLM_CONFIG = _config.get('llm', {})
_MAX_RETRIES = 3

# Cost estimates per 1M tokens (claude-sonnet-4)
_INPUT_COST_PER_M = 3.0
_OUTPUT_COST_PER_M = 15.0

# ── Logger ────────────────────────────────────────────────────────────────────
_logger = logging.getLogger('wikiloop.llm')
_logger.setLevel(logging.DEBUG)
if not _logger.handlers:
    _fh = RotatingFileHandler(_LOG_DIR / 'llm.log', maxBytes=1_000_000, backupCount=3)
    _fh.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
    _logger.addHandler(_fh)

_http = httpx.Client(timeout=120)


# ── Provider classes ──────────────────────────────────────────────────────────

class BaseProvider:
    """Abstract provider. All providers implement complete()."""
    name: str = 'base'
    model: str = ''

    def complete(self, prompt: str, system: str, max_tokens: int) -> dict:
        """Returns {'text': str, 'input_tokens': int, 'output_tokens': int}"""
        raise NotImplementedError


class OpenAICompatibleProvider(BaseProvider):
    """Works for OpenRouter, Groq, and OpenAI — all use the same API shape."""

    def __init__(self, name: str, base_url: str, api_key: str, model: str):
        self.name = name
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.model = model
        self._url = f"{self.base_url}/chat/completions"
        self._headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json',
        }

    def complete(self, prompt: str, system: str, max_tokens: int) -> dict:
        messages = []
        if system:
            messages.append({'role': 'system', 'content': system})
        messages.append({'role': 'user', 'content': prompt})

        body = {'model': self.model, 'max_tokens': max_tokens, 'messages': messages}
        resp = _http.post(self._url, headers=self._headers, json=body)
        if resp.status_code != 200:
            raise Exception(f"{self.name} {resp.status_code}: {resp.text[:300]}")

        data = resp.json()
        text = data['choices'][0]['message']['content']
        usage = data.get('usage', {})
        return {
            'text': text,
            'input_tokens': usage.get('prompt_tokens', 0),
            'output_tokens': usage.get('completion_tokens', 0),
        }


class BedrockProvider(BaseProvider):
    """AWS Bedrock — uses boto3 with IAM auth."""

    def __init__(self, model: str, region: str):
        self.name = 'bedrock'
        self.model = model
        self.region = region

    def complete(self, prompt: str, system: str, max_tokens: int) -> dict:
        import boto3
        client = boto3.client('bedrock-runtime', region_name=self.region)

        body: dict = {
            'anthropic_version': 'bedrock-2023-05-31',
            'max_tokens': max_tokens,
            'messages': [{'role': 'user', 'content': prompt}],
        }
        if system:
            body['system'] = system

        response = client.invoke_model(
            modelId=self.model,
            body=json.dumps(body),
        )
        result = json.loads(response['body'].read())
        usage = result.get('usage', {})
        return {
            'text': result['content'][0]['text'],
            'input_tokens': usage.get('input_tokens', 0),
            'output_tokens': usage.get('output_tokens', 0),
        }


class VertexAIProvider(BaseProvider):
    """Google Vertex AI — uses anthropic[vertex] SDK."""

    def __init__(self, model: str, project_id: str, location: str):
        self.name = 'vertexai'
        self.model = model
        self.project_id = project_id
        self.location = location

    def complete(self, prompt: str, system: str, max_tokens: int) -> dict:
        from anthropic import AnthropicVertex
        client = AnthropicVertex(project_id=self.project_id, region=self.location)
        msg = client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            system=system or '',
            messages=[{'role': 'user', 'content': prompt}],
        )
        return {
            'text': msg.content[0].text,
            'input_tokens': msg.usage.input_tokens,
            'output_tokens': msg.usage.output_tokens,
        }


# ── Provider factory ──────────────────────────────────────────────────────────

def _build_provider(provider_name: str, model_override: str = '',
                    api_key_env_override: str = '') -> BaseProvider:
    """Build a provider instance from config."""
    providers_cfg = _LLM_CONFIG.get('providers', {})
    pcfg = providers_cfg.get(provider_name, {})

    model = model_override or pcfg.get('default_model', '')

    if provider_name in ('openrouter', 'groq', 'openai'):
        key_env = api_key_env_override or pcfg.get('api_key_env', '')
        api_key = os.getenv(key_env, '')
        if not api_key:
            raise ValueError(f"Missing env var {key_env} for provider {provider_name}")
        base_url = pcfg.get('base_url', '')
        return OpenAICompatibleProvider(provider_name, base_url, api_key, model)

    elif provider_name == 'bedrock':
        region_env = pcfg.get('region_env', 'AWS_REGION')
        region = os.getenv(region_env, pcfg.get('default_region', 'us-east-1'))
        return BedrockProvider(model, region)

    elif provider_name == 'vertexai':
        project_env = pcfg.get('project_env', 'GCP_PROJECT_ID')
        location_env = pcfg.get('location_env', 'GCP_LOCATION')
        project_id = os.getenv(project_env, '')
        location = os.getenv(location_env, pcfg.get('default_location', 'us-east5'))
        if not project_id:
            raise ValueError(f"Missing env var {project_env} for Vertex AI")
        return VertexAIProvider(model, project_id, location)

    else:
        raise ValueError(f"Unknown provider: {provider_name}")


# Cache built providers
_primary: BaseProvider | None = None
_fallback: BaseProvider | None = None


def _get_provider() -> BaseProvider:
    """Get or build the primary provider."""
    global _primary
    if _primary is None:
        name = _LLM_CONFIG.get('provider', 'openrouter')
        model = _LLM_CONFIG.get('model', '')
        key_env = _LLM_CONFIG.get('api_key_env', '')
        _primary = _build_provider(name, model, key_env)
        _logger.info('primary provider: %s (%s)', _primary.name, _primary.model)
    return _primary


def _get_fallback() -> BaseProvider | None:
    """Get or build the fallback provider, if configured."""
    global _fallback
    fallback_name = _LLM_CONFIG.get('fallback_provider', '')
    if not fallback_name:
        return None
    if _fallback is None:
        try:
            model = _LLM_CONFIG.get('fallback_model', '')
            key_env = _LLM_CONFIG.get('fallback_api_key_env', '')
            _fallback = _build_provider(fallback_name, model, key_env)
            _logger.info('fallback provider: %s (%s)', _fallback.name, _fallback.model)
        except Exception as e:
            _logger.warning('fallback provider %s unavailable: %s', fallback_name, e)
            return None
    return _fallback


# ── Public API (contract — never change signatures) ──────────────────────────

def _call_api(prompt: str, system: str = '', max_tokens: int = 4096) -> dict:
    """Low-level API call with retry and fallback. Returns response dict."""
    provider = _get_provider()
    last_err = None

    for attempt in range(1, _MAX_RETRIES + 1):
        try:
            result = provider.complete(prompt, system, max_tokens)
            cost = (result['input_tokens'] * _INPUT_COST_PER_M +
                    result['output_tokens'] * _OUTPUT_COST_PER_M) / 1_000_000
            result['cost'] = cost
            _logger.info('provider=%s | model=%s | in=%d | out=%d | cost=$%.4f | attempt=%d',
                         provider.name, provider.model,
                         result['input_tokens'], result['output_tokens'], cost, attempt)
            return result
        except Exception as e:
            last_err = e
            _logger.warning('attempt %d (%s) failed: %s', attempt, provider.name, e)
            # Don't retry credit exhaustion (402) — fail fast
            if '402' in str(e):
                _logger.error('credit exhaustion (402) — not retrying')
                break
            if attempt < _MAX_RETRIES:
                time.sleep(2 ** attempt)

    # Primary exhausted — try fallback
    fallback = _get_fallback()
    if fallback:
        _logger.warning('primary %s failed — trying fallback %s', provider.name, fallback.name)
        try:
            result = fallback.complete(prompt, system, max_tokens)
            cost = (result['input_tokens'] * _INPUT_COST_PER_M +
                    result['output_tokens'] * _OUTPUT_COST_PER_M) / 1_000_000
            result['cost'] = cost
            _logger.info('FALLBACK | provider=%s | model=%s | in=%d | out=%d',
                         fallback.name, fallback.model,
                         result['input_tokens'], result['output_tokens'])
            return result
        except Exception as fb_err:
            _logger.error('fallback %s also failed: %s', fallback.name, fb_err)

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
    if text.startswith('```'):
        lines = text.split('\n')
        text = '\n'.join(lines[1:-1])
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        parsed = {"contradictions": [], "missing_claims": [], "stale": []}
    for key in ("contradictions", "missing_claims", "stale"):
        if key not in parsed:
            parsed[key] = []
    return parsed
