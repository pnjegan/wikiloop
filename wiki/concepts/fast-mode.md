# Fast Mode

Fast mode is a beta feature for Claude Opus 4.6 that provides significantly faster output token generation by using an optimized inference configuration. It delivers up to 2.5x higher output tokens per second at premium pricing.

## Overview

Fast mode runs the same model weights with a faster inference configuration—there is no change to intelligence or capabilities. The speed benefits focus on output tokens per second (OTPS) rather than time to first token (TTFT).

**Current status**: Beta (research preview) with limited availability via waitlist

## Supported Models

- Claude Opus 4.6 (`claude-opus-4-6`)

## Usage

Enable fast mode by setting `speed: "fast"` in API requests and including the beta header:

```python
response = client.beta.messages.create(
    model="claude-opus-4-6",
    max_tokens=4096,
    speed="fast",
    betas=["fast-mode-2026-02-01"],
    messages=[{"role": "user", "content": "Your prompt"}]
)
```

The response `usage` object includes a `speed` field indicating which speed was used (`"fast"` or `"standard"`).

## Pricing

Fast mode is priced at 6x standard Opus rates:

| Token Type | Price |
|------------|-------|
| Input | $30 / MTok |
| Output | $150 / MTok |

Pricing modifiers stack:
- Prompt caching multipliers apply on top of fast mode pricing
- Data residency multipliers apply on top of fast mode pricing

## Rate Limits

Fast mode has dedicated rate limits separate from standard Opus limits. When exceeded, the API returns HTTP 429 with rate limit headers:

- `anthropic-fast-input-tokens-limit`: Maximum input tokens per minute
- `anthropic-fast-input-tokens-remaining`: Remaining input tokens
- `anthropic-fast-input-tokens-reset`: Reset time
- `anthropic-fast-output-tokens-limit`: Maximum output tokens per minute
- `anthropic-fast-output-tokens-remaining`: Remaining output tokens
- `anthropic-fast-output-tokens-reset`: Reset time

## Retries and Fallback

### Automatic Retries

The Anthropic SDKs automatically retry rate-limited requests up to 2 times (configurable via `max_retries`), respecting the `retry-after` header. Fast mode uses continuous token replenishment, so retry delays are typically short.

### Falling Back to Standard Speed

To fall back to standard speed instead of waiting:

1. Set `max_retries=0` on the initial fast request
2. Catch `RateLimitError`
3. Retry without `speed: "fast"`

**Important**: Switching between fast and standard speed invalidates the prompt cache. Different speeds do not share cached prefixes.

```python
def create_message_with_fast_fallback(**params):
    try:
        return client.beta.messages.create(**params, max_retries=0)
    except anthropic.RateLimitError:
        if params.get("speed") == "fast":
            del params["speed"]
            return client.beta.messages.create(**params)
        raise
```

## Considerations

**Prompt caching**: Switching between fast and standard speed invalidates the cache. Requests at different speeds do not share cached prefixes.

**Model support**: Currently limited to Opus 4.6. Sending `speed: "fast"` with unsupported models returns an error.

**Performance focus**: Benefits concentrate on OTPS, not TTFT.

**Not available with**:
- Batch API
- Priority Tier

**Data retention**: Eligible for Zero Data Retention (ZDR) when your organization has a ZDR arrangement.

## Use Cases

**Ideal for**:
- Latency-sensitive applications requiring rapid output
- Agentic workflows with real-time interaction
- Code generation and refactoring tools
- Interactive assistants with streaming responses

**Not optimal for**:
- Batch processing (use Batch API instead)
- Cost-sensitive workloads where standard speed suffices
- Workflows optimized around TTFT rather than OTPS