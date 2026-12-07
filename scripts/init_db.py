import sqlite3
from pathlib import Path
path=Path("data/research.db"); path.parent.mkdir(parents=True,exist_ok=True)
with sqlite3.connect(path) as conn:
    conn.execute("""CREATE TABLE IF NOT EXISTS research_sources (
      id INTEGER PRIMARY KEY,title TEXT NOT NULL,url TEXT NOT NULL,topic TEXT NOT NULL,summary TEXT NOT NULL)""")
    conn.executemany("INSERT OR IGNORE INTO research_sources(id,title,url,topic,summary) VALUES(?,?,?,?,?)",[
      (1,"Anthropic Messages API","https://docs.anthropic.com/en/api/messages","claude api","Messages API reference for creating Claude message responses."),
      (2,"Prompt caching","https://platform.claude.com/docs/en/build-with-claude/prompt-caching","prompt caching","Prompt caching reuses stable prompt prefixes and reports cache creation/read tokens."),
      (3,"Claude Agent SDK","https://docs.claude.com/en/docs/claude-code/sdk","agent sdk","Claude Agent SDK provides a higher-level agent runtime; this project uses the client SDK and implements its own Messages API loop.")])
print(f"Initialized {path}")
