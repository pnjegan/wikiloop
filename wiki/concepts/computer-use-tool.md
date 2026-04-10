---
explored: false
confidence: high
wiki_role: article
---

# Computer Use Tool

The computer use tool is Claude's beta capability for autonomous desktop interaction through screenshot analysis and direct control of mouse and keyboard actions.

## Overview

Computer use enables Claude to:
- **Screenshot capture** — See the current desktop state
- **Mouse control** — Click, drag, move cursor, and use different mouse buttons
- **Keyboard input** — Type text and execute keyboard shortcuts
- **Desktop automation** — Interact with any application or web interface

Claude achieves state-of-the-art performance on WebArena, a benchmark for autonomous web navigation, demonstrating strong multi-step task completion capabilities.

## Beta Requirements

The feature requires specific beta headers:
- `"computer-use-2025-11-24"` for Claude Opus 4.6, Sonnet 4.6, Opus 4.5
- `"computer-use-2025-01-24"` for older models (Sonnet 4.5, Haiku 4.5, etc.)

## Architecture

### Computing Environment

Computer use requires a sandboxed environment with:
1. **Virtual display** — X11 server (Xvfb) for rendering desktop interface
2. **Desktop environment** — Lightweight UI with window manager and panel
3. **Applications** — Pre-installed Linux applications (Firefox, LibreOffice, etc.)
4. **Tool implementations** — Code translating Claude's requests into environment operations
5. **Agent loop** — Communication handler between Claude and environment

### Agentic Loop Pattern

1. Claude assesses if computer use can help with user query
2. Claude constructs properly formatted tool use request
3. Application extracts tool name and input from Claude's response
4. Tool execution occurs in container/VM environment
5. Results return to Claude via `tool_result` content block
6. Loop continues until task completion or iteration limit

## Available Actions

### Basic Actions (All Versions)
- `screenshot` — Capture current display
- `left_click` — Click at coordinates [x, y]
- `type` — Type text string
- `key` — Press key combinations (e.g., "ctrl+s")
- `mouse_move` — Move cursor to coordinates

### Enhanced Actions (`computer_20250124`)
- `scroll` — Directional scrolling with amount control
- `left_click_drag` — Click and drag between coordinates
- `right_click`, `middle_click` — Additional mouse buttons
- `double_click`, `triple_click` — Multiple clicks
- `left_mouse_down`, `left_mouse_up` — Fine-grained click control
- `hold_key` — Hold key for specified duration
- `wait` — Pause between actions

### Enhanced Actions (`computer_20251124`)
- All `computer_20250124` actions
- `zoom` — View specific screen region at full resolution

## Security Considerations

### Risk Mitigation
1. Use dedicated VMs or containers with minimal privileges
2. Avoid sensitive data access (login credentials, personal information)
3. Implement allowlist for internet access
4. Require human confirmation for consequential decisions
5. Isolate Claude from sensitive data to prevent prompt injection

### Prompt Injection Protection

Anthropic provides automatic classifiers that:
- Detect potential prompt injections in screenshots
- Automatically request user confirmation before proceeding
- Can be disabled for fully autonomous use cases

## Implementation Guidelines

### Coordinate Scaling

API constraints limit images to 1568px max edge and ~1.15MP total. Screenshots get downsampled, requiring coordinate transformation:

```python
def get_scale_factor(width, height):
    long_edge = max(width, height)
    total_pixels = width * height
    long_edge_scale = 1568 / long_edge
    total_pixels_scale = math.sqrt(1_150_000 / total_pixels)
    return min(1.0, long_edge_scale, total_pixels_scale)

# Scale coordinates back up when executing actions
def execute_click(x, y):
    screen_x = x / scale
    screen_y = y / scale
    perform_click(screen_x, screen_y)
```

### Performance Optimization

1. **Display dimensions** — Use 1024x768 for general tasks, 1280x800 for web apps
2. **Action timing** — Add delays for UI response (0.5s typical)
3. **Screenshot compression** — Use efficient encoding for large images
4. **Validation** — Check coordinate bounds and action safety

### Prompting Best Practices

1. Specify simple, well-defined tasks with explicit steps
2. Prompt for screenshot verification: "After each step, take a screenshot and evaluate..."
3. Use keyboard shortcuts for tricky UI elements
4. Include example screenshots for repeatable tasks
5. Provide credentials in XML tags when needed: `<username>user</username>`

## Limitations

1. **Latency** — Current speed insufficient for real-time human interaction
2. **Computer vision accuracy** — May make coordinate mistakes or hallucinate
3. **Tool selection reliability** — Potential errors in complex multi-app scenarios
4. **Scrolling reliability** — Improved in Sonnet 3.7 with dedicated scroll actions
5. **Spreadsheet interaction** — Better cell selection with fine-grained mouse controls
6. **Account creation limits** — Restricted on social/communications platforms
7. **Vulnerability persistence** — Jailbreaking and prompt injection risks remain
8. **Precision requirements** — Not suitable for tasks requiring perfect accuracy

## Pricing

- **System prompt overhead**: 466-499 tokens
- **Tool definition cost**: 735 tokens per computer use tool
- **Additional costs**: Screenshot images (vision pricing) + tool results

## Reference Implementation

Anthropic provides a complete reference implementation including:
- Dockerized environment suitable for computer use
- Tool implementations for all computer use actions
- Agent loop handling Claude API communication
- Web interface for interaction
- Example workflows and integrations

## Data Retention

Computer use is client-side — all screenshots, actions, and files remain in your environment. Anthropic processes images in real-time but doesn't retain them. This makes computer use eligible for Zero Data Retention (ZDR) arrangements.