"""Local research tools exposed to Claude."""
from __future__ import annotations
import re
import sqlite3
from pathlib import Path
from typing import Any
from ddgs import DDGS

TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {"name":"web_search","description":"Search the public web for recent information; returns titles, URLs and snippets.",
     "input_schema":{"type":"object","properties":{"query":{"type":"string"},"max_results":{"type":"integer","minimum":1,"maximum":10}},
                     "required":["query"],"additionalProperties":False}},
    {"name":"knowledge_lookup","description":"Search local Markdown and text knowledge-base files.",
     "input_schema":{"type":"object","properties":{"query":{"type":"string"},"limit":{"type":"integer","minimum":1,"maximum":10}},
                     "required":["query"],"additionalProperties":False}},
    {"name":"database_query","description":"Run one read-only SELECT or WITH query against the research SQLite database.",
     "input_schema":{"type":"object","properties":{"sql":{"type":"string"}},
                     "required":["sql"],"additionalProperties":False}},
]

def _readonly_authorizer(action, arg1, arg2, db_name, trigger_name):
    writes = {sqlite3.SQLITE_INSERT,sqlite3.SQLITE_UPDATE,sqlite3.SQLITE_DELETE,
      sqlite3.SQLITE_CREATE_INDEX,sqlite3.SQLITE_CREATE_TABLE,sqlite3.SQLITE_CREATE_TEMP_INDEX,
      sqlite3.SQLITE_CREATE_TEMP_TABLE,sqlite3.SQLITE_CREATE_TEMP_TRIGGER,sqlite3.SQLITE_CREATE_TEMP_VIEW,
      sqlite3.SQLITE_CREATE_TRIGGER,sqlite3.SQLITE_CREATE_VIEW,sqlite3.SQLITE_DROP_INDEX,
      sqlite3.SQLITE_DROP_TABLE,sqlite3.SQLITE_DROP_TEMP_INDEX,sqlite3.SQLITE_DROP_TEMP_TABLE,
      sqlite3.SQLITE_DROP_TEMP_TRIGGER,sqlite3.SQLITE_DROP_TEMP_VIEW,sqlite3.SQLITE_DROP_TRIGGER,
      sqlite3.SQLITE_DROP_VIEW,sqlite3.SQLITE_ALTER_TABLE,sqlite3.SQLITE_REINDEX,
      sqlite3.SQLITE_ANALYZE,sqlite3.SQLITE_ATTACH,sqlite3.SQLITE_DETACH}
    return sqlite3.SQLITE_DENY if action in writes else sqlite3.SQLITE_OK

class ResearchTools:
    def __init__(self, knowledge_dir: Path, database_path: Path, web_max_results: int = 5):
        self.knowledge_dir, self.database_path = knowledge_dir, database_path
        self.web_max_results = web_max_results

    def web_search(self, query: str, max_results: int | None = None) -> dict[str, Any]:
        count = max(1, min(int(max_results or self.web_max_results), 10))
        try:
            results = list(DDGS().text(query, max_results=count))
            return {"query":query,"results":[{"title":r.get("title",""),"url":r.get("href",""),"snippet":r.get("body","")} for r in results]}
        except Exception as exc:
            return {"query":query,"error":f"Web search failed: {type(exc).__name__}: {exc}","results":[]}

    def knowledge_lookup(self, query: str, limit: int = 5) -> dict[str, Any]:
        terms = [t.lower() for t in re.findall(r"\\w+", query) if len(t)>2]
        hits=[]
        if not self.knowledge_dir.exists():
            return {"query":query,"results":[],"note":"Knowledge directory does not exist yet."}
        for path in sorted(self.knowledge_dir.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in {".md",".txt"}: continue
            try: content=path.read_text(encoding="utf-8",errors="replace")
            except OSError: continue
            for paragraph in [p.strip() for p in re.split(r"\\n\\s*\\n",content) if p.strip()]:
                score=sum(paragraph.lower().count(term) for term in terms)
                if score: hits.append({"file":str(path),"score":score,"excerpt":paragraph[:1400]})
        hits.sort(key=lambda item:item["score"],reverse=True)
        return {"query":query,"results":hits[:max(1,min(limit,10))]}

    def database_query(self, sql: str) -> dict[str, Any]:
        statement=sql.strip()
        if not re.match(r"^(SELECT|WITH)\\b",statement,flags=re.IGNORECASE):
            return {"error":"Only SELECT or WITH queries are permitted."}
        if ";" in statement.rstrip(";"): return {"error":"Only one SQL statement is permitted."}
        if not self.database_path.exists(): return {"error":f"Database not found: {self.database_path}. Run python scripts/init_db.py."}
        try:
            uri=f"file:{self.database_path.resolve()}?mode=ro"
            with sqlite3.connect(uri,uri=True,timeout=5) as conn:
                conn.row_factory=sqlite3.Row
                conn.set_authorizer(_readonly_authorizer)
                cursor=conn.execute(statement.rstrip(";"))
                rows=[dict(row) for row in cursor.fetchmany(100)]
                return {"columns":[d[0] for d in cursor.description or []],"rows":rows,"row_limit":100}
        except sqlite3.Error as exc: return {"error":f"Database query failed: {exc}"}

    def dispatch(self, name: str, payload: dict[str, Any]) -> dict[str, Any]:
        if name=="web_search": return self.web_search(**payload)
        if name=="knowledge_lookup": return self.knowledge_lookup(**payload)
        if name=="database_query": return self.database_query(**payload)
        return {"error":f"Unknown tool: {name}"}
