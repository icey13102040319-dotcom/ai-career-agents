"""Agent 1 workflow — 6-step project knowledge base builder."""
import asyncio
import json
from pathlib import Path
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

from shared.llm import chat
from .prompts import SYSTEM_PROMPT, FOLLOWUP_QUESTIONS

console = Console()

STEPS = {
    "1": "读取简历与基本信息 → 输出候选人画像、项目清单、能力标签",
    "2": "识别与拆分所有项目 → 主项目 / 子项目 / 关键模块四级结构",
    "3": "逐项目追问补全 → 信息不足时主动追问，不编造",
    "4": "生成项目文档初稿 → STAR-W 格式，聚焦事实准确性",
    "5": "用户修改确认 → 审核初稿，修正错误，补充遗漏",
    "6": "存入知识库 → 归档到飞书 Wiki 或本地文件",
}


async def run_step(messages: list, user_input: str) -> str:
    """Send user input to LLM and return the response."""
    messages.append({"role": "user", "content": user_input})
    response = await chat(messages)
    messages.append({"role": "assistant", "content": response})
    return response


async def step1_read_resume(messages: list, resume_path: str | None = None) -> None:
    """Step 1: Read resume and basic info, output candidate profile."""
    console.print(Panel.fit("Step 1: 读取简历与基本信息", style="bold blue"))

    if resume_path and Path(resume_path).exists():
        resume_text = Path(resume_path).read_text(encoding="utf-8")
        prompt = f"""请读取以下简历内容，输出：
1. 候选人画像（姓名/学校/方向/求职意向）
2. 初步项目清单（从简历中识别所有项目经历）
3. 能力标签

简历内容：
{resume_text[:8000]}

请以结构化格式输出。如果信息不足，提出具体追问。"""
        response = await run_step(messages, prompt)
        console.print(Markdown(response))
    else:
        console.print("[yellow]未提供简历文件。请直接在对话中描述你的背景和项目经历。[/yellow]")


async def step2_decompose(messages: list) -> None:
    """Step 2: Decompose all projects into main/sub/module/story levels."""
    console.print(Panel.fit("Step 2: 识别与拆分所有项目", style="bold blue"))
    prompt = "请将我的所有经历拆分为 主项目 → 子项目 → 关键模块 → 可讲故事点 四级结构。优先按时间倒序排列。"
    response = await run_step(messages, prompt)
    console.print(Markdown(response))


async def step3_followup(messages: list) -> None:
    """Step 3: Ask follow-up questions for each project, one by one."""
    console.print(Panel.fit("Step 3: 逐项目追问补全", style="bold blue"))
    for i, q in enumerate(FOLLOWUP_QUESTIONS, 1):
        prompt = f"针对当前正在梳理的项目，请回答以下问题（如果信息不足，诚实说'不确定'，我会追问）：\n\n{q}"
        response = await run_step(messages, prompt)
        console.print(Markdown(f"**Q{i}:** {q}\n\n{response}"))
        # In interactive mode, wait for user input here


async def step4_generate(messages: list) -> None:
    """Step 4: Generate full STAR-W project documents."""
    console.print(Panel.fit("Step 4: 生成项目文档初稿", style="bold blue"))
    prompt = """请基于之前的讨论，为每个项目生成完整的 STAR-W 文档。

每个项目文档必须包含：
1. 项目基本信息（表格）
2. 项目一句话定义
3. STAR-W 完整版（S/T/A/R/W）
4. 子模块 STAR（如有）
5. 风险点与不足
6. 可量化指标
7. 后续优化思考

要求：量化优先、强调 why/how、避免空泛、不编造数据。"""
    response = await run_step(messages, prompt)
    console.print(Markdown(response))


async def run_full_workflow(
    resume_path: str | None = None,
    output_dir: str = "output",
) -> None:
    """Execute the full 6-step Agent 1 workflow."""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    Path(output_dir).mkdir(parents=True, exist_ok=True)

    await step1_read_resume(messages, resume_path)

    if console.input("\n[yellow]继续 Step 2? (y/n): [/yellow]").strip().lower() != "y":
        return
    await step2_decompose(messages)

    if console.input("\n[yellow]继续 Step 3 追问补全? (y/n): [/yellow]").strip().lower() != "y":
        return
    await step3_followup(messages)

    if console.input("\n[yellow]继续 Step 4 生成初稿? (y/n): [/yellow]").strip().lower() != "y":
        return
    await step4_generate(messages)

    # Save output
    output_path = Path(output_dir) / "project_knowledge_base.md"
    output_path.write_text(messages[-1]["content"], encoding="utf-8")
    console.print(f"\n[green]✅ 项目知识库已保存到: {output_path}[/green]")
