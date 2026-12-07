from dataclasses import dataclass
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    api_key: str
    model: str
    max_tokens: int
    thinking_budget_tokens: int
    max_tool_rounds: int
    database_path: Path
    knowledge_dir: Path
    metrics_path: Path
    web_search_max_results: int
    price_input_per_mtok: float
    price_output_per_mtok: float
    price_cache_write_per_mtok: float
    price_cache_read_per_mtok: float

    @classmethod
    def from_env(cls) -> 'Settings':
        return cls(
            api_key=os.getenv('ANTHROPIC_API_KEY', ''),
            model=os.getenv('CLAUDE_MODEL', 'claude-sonnet-4-5-20250929'),
            max_tokens=int(os.getenv('MAX_TOKENS', '12000')),
            thinking_budget_tokens=int(os.getenv('THINKING_BUDGET_TOKENS', '8000')),
            max_tool_rounds=int(os.getenv('MAX_TOOL_ROUNDS', '8')),
            database_path=Path(os.getenv('DATABASE_PATH', 'data/research.db')),
            knowledge_dir=Path(os.getenv('KNOWLEDGE_DIR', 'data/knowledge')),
            metrics_path=Path(os.getenv('METRICS_PATH', 'data/metrics.jsonl')),
            web_search_max_results=int(os.getenv('WEB_SEARCH_MAX_RESULTS', '5')),
            price_input_per_mtok=float(os.getenv('PRICE_INPUT_PER_MTOK', '0')),
            price_output_per_mtok=float(os.getenv('PRICE_OUTPUT_PER_MTOK', '0')),
            price_cache_write_per_mtok=float(os.getenv('PRICE_CACHE_WRITE_PER_MTOK', '0')),
            price_cache_read_per_mtok=float(os.getenv('PRICE_CACHE_READ_PER_MTOK', '0')),
        )
