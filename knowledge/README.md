# QM5H — Knowledge Base

## 3 Files, 3 Use Cases

| File | Format | Dùng để |
|------|--------|---------|
| `qm5h_v1_knowledge.jsonl` | Plain JSONL | Đọc tay, Alpaca fine-tune, OpenAI format |
| `qm5h_v1_knowledge.db`    | **SQLite binary** | Import vào AI tools: LangChain, LlamaIndex, Jan.ai |
| `qm5h_v1_knowledge.qkb`   | **QKB1 binary** | On-brand với `.bin`/`.qbc`, CRC32 verified, Python load |

> **Để tạo lại file .db và .qkb từ .jsonl:**
> ```bash
> python tools/build_knowledge.py
> ```

---

## Import vào đâu?

### Jan.ai (local LLM — dễ nhất)
```
Settings → Knowledge → Add File
→ chọn qm5h_v1_knowledge.db hoặc .jsonl
→ Attach to conversation → hỏi về QM5H
```

### LangChain (Python RAG)
```python
from langchain_community.utilities import SQLDatabase

db = SQLDatabase.from_uri("sqlite:///knowledge/qm5h_v1_knowledge.db")
result = db.run("SELECT instruction, output FROM entries WHERE tags LIKE '%kalman%'")
```

### LlamaIndex (Python RAG)
```python
from llama_index.readers.database import DatabaseReader

reader = DatabaseReader(uri="sqlite:///knowledge/qm5h_v1_knowledge.db")
docs = reader.load_data(query="SELECT instruction || ' ' || output AS text FROM entries")
```

### Python trực tiếp (load .qkb binary)
```python
from tools.build_knowledge import load_qkb

entries = load_qkb("knowledge/qm5h_v1_knowledge.qkb")
# CRC32 tự động verified, decompress, trả về list[dict]
for e in entries:
    print(e["id"], "—", e["instruction"][:60])
```

### SQLite FTS (tìm kiếm toàn văn)
```bash
sqlite3 knowledge/qm5h_v1_knowledge.db \
  "SELECT id, instruction FROM entries_fts WHERE entries_fts MATCH 'Kalman OR Kelly';"
```

---

## QKB1 Binary Format

## File: `qm5h_v1_knowledge.jsonl`

Structured instruction-tuning dataset covering the complete **QM5H v1.0** architecture.  
Each line is a valid JSON object (JSONL format). **~20 curated Q&A pairs** in this release; PRs welcome.

---

## Schema

```json
{
  "id":          "qm5h-NNN",
  "instruction": "Question or task description (plain English)",
  "input":       "",
  "output":      "Detailed answer with formulas, code, or explanations",
  "source":      "XX_filename.md",
  "tags":        ["tag1", "tag2"]
}
```

---

## Usage Examples

### 1. LangChain RAG (Retrieval-Augmented Generation)

```python
from langchain.document_loaders import JSONLoader

loader = JSONLoader(
    file_path="knowledge/qm5h_v1_knowledge.jsonl",
    jq_schema=".instruction + \"\n\" + .output",
    text_content=True,
    json_lines=True,
)
docs = loader.load()
# → Build vector store, query with your trading questions
```

### 2. OpenAI Fine-Tuning Format

```python
import json

with open("knowledge/qm5h_v1_knowledge.jsonl") as f:
    rows = [json.loads(l) for l in f]

openai_format = [
    {
        "messages": [
            {"role": "system", "content": "You are a quant trading assistant specialising in the QM5H stochastic hybrid system."},
            {"role": "user",   "content": row["instruction"]},
            {"role": "assistant", "content": row["output"]},
        ]
    }
    for row in rows
]

with open("knowledge/qm5h_openai_finetune.jsonl", "w") as f:
    for row in openai_format:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
```

### 3. Alpaca / LLaMA Fine-Tuning

```python
import json

with open("knowledge/qm5h_v1_knowledge.jsonl") as f:
    rows = [json.loads(l) for l in f]

# Alpaca format is already compatible — fields: instruction, input, output
alpaca = [{"instruction": r["instruction"], "input": r["input"], "output": r["output"]} for r in rows]
print(f"Dataset: {len(alpaca)} examples")
```

### 4. LlamaIndex Vector Index

```python
from llama_index.core import SimpleDirectoryReader, VectorStoreIndex

# Point at the knowledge/ folder
docs = SimpleDirectoryReader("knowledge/").load_data()
index = VectorStoreIndex.from_documents(docs)
query_engine = index.as_query_engine()

response = query_engine.query("How does the Kelly fraction affect position sizing in QM5H?")
print(response)
```

---

## Topics Covered

| Tag | Entries |
|-----|---------|
| `architecture` | System overview, hybrid automaton |
| `regime` | Hurst, Markov switching, HMM |
| `kalman` | Joseph-form filter, NIS gating |
| `ornstein-uhlenbeck` | OU MLE, AR(1) OLS, halflife |
| `DCA` | Grid mechanics, Z-score, basket management |
| `kelly` | Fractional Kelly, vol targeting, Merton |
| `risk-management` | CVaR, risk of ruin, equity guard |
| `bytecode` | QBC1 ISA, stack VM, termination proof |
| `binary` | 128-byte preset, IEEE-754, CRC32 |
| `MQL5` | Module architecture, O(1) algorithms |
| `validation` | Walk-forward, DSR, Monte Carlo |
| `deployment` | VPS checklist, forward test |
| `failure-modes` | Postmortem, debugging |
| `python` | Code examples, decode tutorials |

---

## Contributing

To add entries, follow the schema above and submit a PR.  
Good entry criteria:
- Covers a concept from docs 01–24 not already in the dataset
- Output is accurate, specific, and includes formulas or code where relevant
- Tags match existing taxonomy
