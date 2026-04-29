import os
import fitz
from docx import Document


class DocumentParserAgent:
    """
    文档解析 Agent：读取 Word 或 PDF，提取段落、标题、图注、表注和参考文献。
    """

    def __init__(self, file_path: str):
        self.file_path = file_path
        self.file_ext = os.path.splitext(file_path)[1].lower()

    def parse(self) -> dict:
        if self.file_ext == ".docx":
            return self._parse_docx()
        if self.file_ext == ".pdf":
            return self._parse_pdf()
        raise ValueError("Unsupported file type")

    def _parse_docx(self) -> dict:
        document = Document(self.file_path)
        paragraphs = []
        headings = []
        figure_captions = []
        table_captions = []
        references = []
        in_reference_section = False

        for idx, para in enumerate(document.paragraphs):
            text = para.text.strip()
            if not text:
                continue

            style_name = para.style.name if para.style else ""
            paragraph_info = {"index": idx + 1, "text": text, "style": style_name}
            paragraphs.append(paragraph_info)

            if "Heading" in style_name or "标题" in style_name:
                headings.append(paragraph_info)
            if text.startswith("图") or text.lower().startswith("fig"):
                figure_captions.append(paragraph_info)
            if text.startswith("表") or text.lower().startswith("table"):
                table_captions.append(paragraph_info)
            if text.startswith("参考文献") or text.lower().startswith("references"):
                in_reference_section = True
            if in_reference_section:
                references.append(paragraph_info)

        return {
            "file_type": "docx",
            "paragraphs": paragraphs,
            "headings": headings,
            "figure_captions": figure_captions,
            "table_captions": table_captions,
            "references": references
        }

    def _parse_pdf(self) -> dict:
        doc = fitz.open(self.file_path)
        paragraphs = []
        headings = []
        figure_captions = []
        table_captions = []
        references = []
        paragraph_index = 1
        in_reference_section = False

        for page_index, page in enumerate(doc):
            text = page.get_text()
            lines = [line.strip() for line in text.split("\n") if line.strip()]

            for line in lines:
                paragraph_info = {
                    "index": paragraph_index,
                    "page": page_index + 1,
                    "text": line,
                    "style": "PDF_TEXT"
                }
                paragraphs.append(paragraph_info)

                if self._looks_like_heading(line):
                    headings.append(paragraph_info)
                if line.startswith("图") or line.lower().startswith("fig"):
                    figure_captions.append(paragraph_info)
                if line.startswith("表") or line.lower().startswith("table"):
                    table_captions.append(paragraph_info)
                if line.startswith("参考文献") or line.lower().startswith("references"):
                    in_reference_section = True
                if in_reference_section:
                    references.append(paragraph_info)

                paragraph_index += 1

        return {
            "file_type": "pdf",
            "paragraphs": paragraphs,
            "headings": headings,
            "figure_captions": figure_captions,
            "table_captions": table_captions,
            "references": references
        }

    @staticmethod
    def _looks_like_heading(text: str) -> bool:
        if len(text) > 40:
            return False
        heading_keywords = ["摘要", "Abstract", "绪论", "引言", "方法", "实验", "结果", "讨论", "总结", "展望", "参考文献", "致谢"]
        if any(keyword in text for keyword in heading_keywords):
            return True
        if text.startswith(("第1章", "第2章", "第3章", "第4章", "第5章", "第6章")):
            return True
        if text.startswith(("1.", "2.", "3.", "4.", "5.", "6.")):
            return True
        return False
