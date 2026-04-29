import os
from datetime import datetime


class ReportAgent:
    """报告生成 Agent：汇总各 Agent 的检查结果并生成 Markdown 报告。"""

    def __init__(self, filename: str, document_data: dict, format_issues: list, typo_issues: list, consistency_issues: list, report_folder: str):
        self.filename = filename
        self.document_data = document_data
        self.format_issues = format_issues
        self.typo_issues = typo_issues
        self.consistency_issues = consistency_issues
        self.report_folder = report_folder

    def generate_markdown_report(self) -> str:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = f"thesis_check_report_{timestamp}.md"
        report_path = os.path.join(self.report_folder, report_filename)
        total_issues = len(self.format_issues) + len(self.typo_issues) + len(self.consistency_issues)

        content = []
        content.append("# 毕业论文格式与错别字校验 Agent 检查报告\n")
        content.append(f"**文件名称：** {self.filename}\n")
        content.append(f"**生成时间：** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        content.append(f"**检测段落数：** {len(self.document_data.get('paragraphs', []))}\n")
        content.append(f"**问题总数：** {total_issues}\n")
        content.append("\n---\n")
        content.append("## 1. 项目解决的核心痛点\n")
        content.append("毕业论文在盲审和提交前通常需要进行多轮人工检查，检查内容包括论文格式、图表编号、参考文献格式、错别字、标点符号、术语一致性和语句通顺性等。人工检查不仅耗时较长，而且容易受到疲劳、经验差异和注意力波动的影响，导致细节问题被遗漏。因此，本项目构建了一个面向毕业论文提交前审查场景的轻量化 Agent，用于辅助完成论文格式和正文质量的自动化检查。")
        content.append("\n## 2. 核心逻辑流\n")
        content.append("本系统采用多 Agent 协作流程，而不是单一规则脚本。各 Agent 按照“解析—检查—复核—报告生成”的长链式逻辑依次工作：\n")
        content.append("1. **文档解析 Agent**：读取 Word 或 PDF 文件，提取段落、标题、图注、表注和参考文献内容；\n2. **格式检查 Agent**：检查图表编号、图注表注格式、参考文献编号和中英文标点混用问题；\n3. **错别字与语句检查 Agent**：基于规则库检查常见错别字、重复用词、口语化表达和冗余表达；\n4. **一致性检查 Agent**：检查术语混用、图表编号重复、英文缩写大小写不一致等问题；\n5. **报告生成 Agent**：整合所有检查结果，生成结构化 Markdown 报告。")
        content.append("\n## 3. 检查结果概览\n")
        content.append(f"- 格式类问题：{len(self.format_issues)} 个\n")
        content.append(f"- 错别字与语句类问题：{len(self.typo_issues)} 个\n")
        content.append(f"- 一致性类问题：{len(self.consistency_issues)} 个\n")
        content.append("\n---\n")
        content.append("## 4. 格式类问题\n")
        content.extend(self._format_issue_list(self.format_issues))
        content.append("\n## 5. 错别字与语句类问题\n")
        content.extend(self._format_issue_list(self.typo_issues))
        content.append("\n## 6. 一致性类问题\n")
        content.extend(self._format_issue_list(self.consistency_issues))
        content.append("\n---\n")
        content.append("## 7. 总结\n")
        if total_issues == 0:
            content.append("本次检查未发现明显的格式、错别字或一致性问题。但自动化检查不能完全替代人工审阅，建议在提交前继续结合学校格式要求进行最终核对。")
        else:
            content.append("本次检查发现若干格式、文字表达和术语一致性问题。建议作者根据报告中的位置和修改建议逐项核对。")

        with open(report_path, "w", encoding="utf-8") as f:
            f.write("\n".join(content))
        return report_path

    @staticmethod
    def _format_issue_list(issues: list) -> list:
        content = []
        if not issues:
            content.append("未发现明显问题。\n")
            return content
        for idx, issue in enumerate(issues, start=1):
            content.append(f"### 问题 {idx}：{issue.get('type', '未知问题')}\n")
            content.append(f"- **位置：** {issue.get('position', '未知位置')}\n")
            content.append(f"- **原文：** {issue.get('original', '')}\n")
            content.append(f"- **修改建议：** {issue.get('suggestion', '')}\n")
        return content
