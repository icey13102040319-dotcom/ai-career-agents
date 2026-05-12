"""Agent 2 CLI — JD Interview Customization Agent."""
import asyncio
import argparse
from pathlib import Path
from .workflow import run_full_workflow


def main():
    parser = argparse.ArgumentParser(
        description="JD Interview Customization Agent — 根据 JD 生成定制面试准备文档"
    )
    parser.add_argument("--company", "-c", type=str, required=True, help="目标公司名称")
    parser.add_argument("--role", "-r", type=str, required=True, help="岗位名称")
    parser.add_argument("--jd", "-j", type=str, help="JD 文本 或 JD 文件路径(.txt/.md)")
    parser.add_argument("--feishu", action="store_true", help="从飞书知识库加载项目（需配置 FEISHU_* 环境变量）")
    parser.add_argument("--output", "-o", type=str, default="output", help="输出目录 (默认: output)")
    args = parser.parse_args()

    # Read JD from file if path provided
    jd_text = args.jd or ""
    if jd_text and Path(jd_text).exists():
        jd_text = Path(jd_text).read_text(encoding="utf-8")

    if not jd_text.strip():
        parser.error("请通过 --jd 提供 JD 文本或文件路径")

    asyncio.run(
        run_full_workflow(
            company=args.company,
            role=args.role,
            jd=jd_text,
            use_feishu=args.feishu,
            output_dir=args.output,
        )
    )


if __name__ == "__main__":
    main()
