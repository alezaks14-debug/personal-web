"""Step 5: Skill Generator — produce a structured Skill from analysis results.

This is a stub for the first version. Generates a minimal placeholder
Skill structure from the parsed/chunked text.
"""
import logging

logger = logging.getLogger(__name__)


def generate_skill(title: str, chunks: list[str], analyses: list[dict]) -> str:
    """Generate a Skill markdown document from analyzed chunks.

    CURRENT STATUS: Placeholder.
    Returns a minimal Skill template with chunk summaries.
    Will be implemented with LLM calls in the next phase.
    """
    logger.info(f"SkillGen stub: generating placeholder skill for '{title}' ({len(chunks)} chunks)")

    total_words = sum(len(c.split()) for c in chunks)

    content = f"""# Skill: {title}

## 概述
本 Skill 由 AI Knowledge Distiller 自动生成。

- **来源文件**: {title}
- **处理块数**: {len(chunks)}
- **总字数**: {total_words}

## 内容摘要
（待 AI 分析阶段实现）

## 核心概念
（待实现）

## 关键洞察
（待实现）

## 可调用问答
（待实现）

---
*此 Skill 由 AI Knowledge Distiller 生成 | 仅供 AI 辅助使用*
"""
    return content
