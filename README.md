# SpiderAI Continue.dev Proxy

A lightweight FastAPI proxy that translates standard OpenAI Chat Completion requests from the [Continue.dev](https://continue.dev/) extension into the custom OpenAI Responses API format used by University of Richmond's **SpiderAI** (e.g. `gpt-4.1`).

## Why is this needed?
Continue expects the standard OpenAI Chat Completions endpoint (`/v1/chat/completions`) and payload format. SpiderAI is configured to only accept the custom OpenAI Responses API (`/v1/responses`). This proxy translates the requests locally so the extension can communicate with SpiderAI.

## Installation & Setup

1. **Clone this repository** (or copy the files into a clean directory).
2. **Set up a virtual environment and install dependencies**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. **Run the proxy**:
   ```bash
   python spider_proxy.py
   ```
   *Keep this terminal window running in the background.*

## Continue Configuration
In your Continue `config.yaml` file (usually located in `~/.continue/config.yaml`), set the `apiBase` of your model to your local proxy address. For example, to set up GPT-4.1:

```yaml
models:
  - name: "SpiderAI GPT-4.1"
    provider: openai
    model: gpt-4.1
    apiBase: "http://127.0.0.1:8000/v1"
    apiKey: "YOUR_SPIDERAI_API_KEY_HERE"
    roles:
      - chat
      - edit
      - apply

context:
  - provider: file
  - provider: code
  - provider: diff
  - provider: terminal
```

## Next Steps
Add specifications for inference hyperparameters, including:
- background
- include
- input
- instructions
- max_output_tokens
- max_tool_calls
- metadata
- model
- parallel_tool_calls
- previous_response_id
- prompt
- prompt_cache_key
- reasoning
- store
- stream
- stream_options
- temperature
- text
- tools
- top_logprobs
- top_p
- truncation
- verbosity
