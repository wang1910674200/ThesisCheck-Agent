import re


class FormatCheckAgent:
    """格式检查 Agent：图注、表注、参考文献、标点混用等规则检查。"""

    def __init__(self, document_data: dict):
        self.document_data = document_data

    def check(self) -> list:
        issues = []
        issues.extend(self._check_figure_captions())
        issues.extend(self._check_table_captions())
        issues.extend(self._check_reference_format())
        issues.extend(self._check_punctuation_spacing())
        return issues

    def _check_figure_captions(self) -> list:
        issues = []
        pattern = re.compile(r"^图\s*\d+[-.]\d+")
        for item in self.document_data.get("figure_captions", []):
            text = item["text"]
            if text.startswith("图") and not pattern.match(text):
                issues.append({
                    "type": "图注格式问题",
                    "position": self._position(item),
                    "original": text,
                    "suggestion": "建议统一为“图 章节号-序号 图题”的格式，例如“图 3-1 模型整体结构”。"
                })
        return issues

    def _check_table_captions(self) -> list:
        issues = []
        pattern = re.compile(r"^表\s*\d+[-.]\d+")
        for item in self.document_data.get("table_captions", []):
            text = item["text"]
            if text.startswith("表") and not pattern.match(text):
                issues.append({
                    "type": "表注格式问题",
                    "position": self._position(item),
                    "original": text,
                    "suggestion": "建议统一为“表 章节号-序号 表题”的格式，例如“表 4-2 不同方法的性能对比”。"
                })
        return issues

    def _check_reference_format(self) -> list:
        issues = []
        for item in self.document_data.get("references", []):
            text = item["text"]
            if text.startswith("参考文献") or len(text) < 8:
                continue
            if not re.match(r"^\s*(\[\d+\]|\d+\.)", text):
                issues.append({
                    "type": "参考文献格式问题",
                    "position": self._position(item),
                    "original": text,
                    "suggestion": "建议检查该参考文献是否缺少编号，常见格式如“[1] 作者. 题名[J]. 期刊名, 年份, 卷(期): 页码.”。"
                })
        return issues

    def _check_punctuation_spacing(self) -> list:
        issues = []
        for item in self.document_data.get("paragraphs", []):
            text = item["text"]
            if " ," in text or " ." in text or " ;" in text or " :" in text:
                issues.append({
                    "type": "英文标点前多余空格",
                    "position": self._position(item),
                    "original": text,
                    "suggestion": "英文逗号、句号、分号、冒号前通常不应添加空格。"
                })
            if re.search(r"[\u4e00-\u9fff],[\u4e00-\u9fff]", text):
                issues.append({
                    "type": "中文句子中使用英文逗号",
                    "position": self._position(item),
                    "original": text,
                    "suggestion": "中文正文中建议使用中文逗号“，”。"
                })
            if re.search(r"[\u4e00-\u9fff]\.[\u4e00-\u9fff]", text):
                issues.append({
                    "type": "中文句子中使用英文句号",
                    "position": self._position(item),
                    "original": text,
                    "suggestion": "中文正文中建议使用中文句号“。”。"
                })
        return issues

    @staticmethod
    def _position(item: dict) -> str:
        if "page" in item:
            return f"第 {item['page']} 页，文本序号 {item['index']}"
        return f"段落 {item['index']}"
