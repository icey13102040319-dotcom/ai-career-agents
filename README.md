# AI Career Agents

> Two AI agents that work together to organize your project experience and prepare you for interviews.

## Agent 1 — Project Knowledge Base Agent

Transforms raw materials (resume, project docs, papers) into structured, reusable project knowledge base using the STAR-W methodology.

```
agent1 --resume resume.txt
```

**6-step workflow:**
1. Read resume & basic info → candidate profile
2. Decompose all projects → 4-level structure
3. Follow-up questions → fill gaps
4. Generate STAR-W draft documents
5. User review & confirm
6. Save to knowledge base

## Agent 2 — JD Interview Customization Agent

Takes a JD and company name, matches against your knowledge base, generates a single tailored interview preparation document.

```
agent2 --company "Chaitin Tech" --role "AI Product Manager" --jd jd.txt
```

**2-step interactive workflow:**
1. Parse JD + match & rank projects (S/A/B) → user confirms
2. Generate full interview doc: company profile → self-intro → project walkthroughs → Q&A

## Project Structure

```
ai-career-agents/
├── agent1_kb/              # Agent 1: Knowledge Base Builder
│   ├── main.py             # CLI entry point
│   ├── workflow.py         # 6-step workflow
│   └── prompts.py          # System prompts & templates
├── agent2_interview/       # Agent 2: Interview Prep
│   ├── main.py             # CLI entry point
│   ├── workflow.py         # 2-step workflow
│   └── prompts.py          # System prompts & templates
├── shared/                 # Shared modules
│   ├── llm.py              # LLM client (DeepSeek / OpenAI)
│   └── feishu_client.py    # Feishu Wiki API client
├── output/                 # Generated documents
├── .env.example            # Environment config template
└── requirements.txt
```

## Quick Start

```bash
# 1. Clone
git clone https://github.com/YOUR_USERNAME/ai-career-agents.git
cd ai-career-agents

# 2. Install
pip install -r requirements.txt

# 3. Configure
cp .env.example .env
# Edit .env — add your LLM API key

# 4. Run Agent 1
python -m agent1_kb.main --resume path/to/your/resume.txt

# 5. Run Agent 2
python -m agent2_interview.main \
  --company "Company Name" \
  --role "Role Title" \
  --jd path/to/jd.txt
```

## LLM Provider

Supports both DeepSeek and OpenAI API. Set `LLM_PROVIDER` in `.env`:

```bash
LLM_PROVIDER=deepseek     # or "openai"
DEEPSEEK_API_KEY=sk-xxx   # if using DeepSeek
OPENAI_API_KEY=sk-xxx     # if using OpenAI
```

## Optional: Feishu Wiki Integration

Set these in `.env` to read/write project knowledge base from Feishu:

```bash
FEISHU_APP_ID=cli_xxx
FEISHU_APP_SECRET=xxx
FEISHU_WIKI_SPACE_ID=xxx
FEISHU_KNOWLEDGE_BASE_NODE=xxx
```

Then run Agent 2 with `--feishu` flag:

```bash
python -m agent2_interview.main --company "..." --role "..." --jd jd.txt --feishu
```

## License

MIT
