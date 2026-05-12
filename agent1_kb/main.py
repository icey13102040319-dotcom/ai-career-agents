"""Agent 1 CLI — Project Knowledge Base Agent."""
import asyncio
import argparse
from .workflow import run_full_workflow


def main():
    parser = argparse.ArgumentParser(
        description="Project Knowledge Base Agent — 将简历和项目经历整理成结构化知识库"
    )
    parser.add_argument("--resume", "-r", type=str, help="简历文件路径 (.txt/.md)")
    parser.add_argument("--output", "-o", type=str, default="output", help="输出目录 (默认: output)")
    args = parser.parse_args()
    asyncio.run(run_full_workflow(resume_path=args.resume, output_dir=args.output))


if __name__ == "__main__":
    main()
