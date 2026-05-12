"""Agent 2 workflow — 2-step JD interview customization."""
import asyncio
from pathlib import Path
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

from shared.llm import chat
from shared.feishu_client import list_kb_projects, fetch_doc_content
from .prompts import SYSTEM_PROMPT

console = Console()


async def load_knowledge_base(feishu: bool = False) -> str:
    """Load project knowledge base content for matching."""
    if feishu:
        projects = await list_kb_projects()
        if not projects:
            return "[Feishu] 未找到知识库项目，请检查 FEISHU_WIKI_SPACE_ID 配置"
        contents = []
        for p in projects:
            doc = await fetch_doc_content(p["obj_token"])
            contents.append(f"## {p['title']}\n{doc[:3000]}")
        return "\n\n---\n\n".join(contents)
    else:
        # Try local output from Agent 1
        local_path = Path("output/project_knowledge_base.md")
        if local_path.exists():
            return local_path.read_text(encoding="utf-8")
        return "[本地] 未找到知识库文件。请先运行 Agent 1 生成，或配置 Feishu 连接。"


async def step1_jd_parse(messages: list, company: str, jd: str, kb_content: str) -> str:
    """Step 1: Parse JD + match projects, return to user for confirmation."""
    console.print(Panel.fit("Step 1: JD 解读 + 项目匹配排序", style="bold blue"))

    prompt = f"""请分析以下 JD 并匹配项目：

## 目标公司
{company}

## 岗位 JD
{jd}

## 项目知识库
{kb_content[:15000]}

请输出：
1. 公司与 JD 解读（公司业务方向、JD 核心能力 Top 3、隐性画像）
2. 项目匹配排序（S/A/B 三级，每级说明匹配理由）

S 级不超过 3 个。等待用户确认后再生成面试文档。"""

    response = await run_step(messages, prompt)
    console.print(Markdown(response))
    return response


async def step2_generate(messages: list, company: str, role: str) -> str:
    """Step 2: Generate the full interview prep document."""
    console.print(Panel.fit("Step 2: 生成面试准备文档", style="bold blue"))

    prompt = f"""请基于刚才确认的项目排序，为 {company} 的 {role} 岗位生成一篇完整的面试准备文档。

文档包含四个部分：
1. 公司与岗位画像（公司简介、JD 核心能力解读、隐性画像）
2. 自我介绍（约 2 分钟，按能力线组织不按时间线，口语化）
3. 项目讲解（S 级项目：一句话概述 + JD视角解读 + 3分钟逐字稿 + 3个深挖问答；A级项目：简要版）
4. 通用问答（职业规划、最大挑战、AI行业观点、3个反向提问）

要求：
- 逐字稿口语化，像真人在说话
- 每个项目从 JD 视角说明为什么相关
- 量化优先、逻辑闭环
- 结合 {company} 的特点定制，不套模板"""

    response = await run_step(messages, prompt)
    console.print(Markdown(response))
    return response


async def run_step(messages: list, user_input: str) -> str:
    """Send user input to LLM and return the response."""
    messages.append({"role": "user", "content": user_input})
    response = await chat(messages)
    messages.append({"role": "assistant", "content": response})
    return response


async def run_full_workflow(
    company: str,
    role: str,
    jd: str,
    use_feishu: bool = False,
    output_dir: str = "output",
) -> None:
    """Execute the 2-step Agent 2 workflow."""
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    # Load knowledge base
    console.print("[dim]正在加载项目知识库...[/dim]")
    kb_content = await load_knowledge_base(feishu=use_feishu)
    console.print(f"[dim]知识库加载完成 ({len(kb_content)} 字符)[/dim]")

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    # Step 1
    await step1_jd_parse(messages, company, jd, kb_content)

    if console.input("\n[yellow]确认项目排序？继续生成面试文档？(y/n): [/yellow]").strip().lower() != "y":
        return

    # Step 2
    doc = await step2_generate(messages, company, role)

    # Save output
    safe_company = company.replace(" ", "_").replace("/", "_")
    output_path = Path(output_dir) / f"{safe_company}_{role}_面试准备.md"
    output_path.write_text(doc, encoding="utf-8")
    console.print(f"\n[green]✅ 面试准备文档已保存到: {output_path}[/green]")
