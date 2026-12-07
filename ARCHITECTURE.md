# Architecture

```mermaid
sequenceDiagram
    participant User
    participant App as Python agent
    participant Claude as Anthropic Messages API
    participant Tools as Tool dispatcher
    participant Ledger as JSONL metrics
    User->>App: Ask research question
    App->>Claude: system + tools + messages + cache_control
    Claude-->>App: assistant content (text and/or tool_use)
    loop While tool_use exists
        App->>Tools: dispatch(name, input)
        Tools-->>App: JSON tool result
        App->>Claude: assistant tool_use + user tool_result
        Claude-->>App: next response
    end
    App->>Ledger: append summed usage/cache/cost
    App-->>User: structured JSON answer + metadata
```

## Components
- **CLI**: accepts normal or `--complex` research prompts.
- **Agent**: owns conversation messages, Messages API calls, tool loop, output parsing.
- **Tool adapters**: web search, local Markdown/TXT retrieval, read-only SQLite.
- **Metrics**: sums usage for every Claude turn and persists JSONL records.
- **Configuration**: environment-driven API key, model, thinking budget, limits, and prices.

## Trust boundaries
- Tool input originates from model output and is validated by the API schema and local handlers.
- Database runs in read-only mode and only accepts one SELECT/WITH statement.
- Web and local documents are untrusted evidence, not instructions.
- API key is read from environment and must never be committed.
