import re
from collections import defaultdict


class ConsistencyCheckAgent:
    """一致性检查 Agent：术语混用、图表编号重复、缩写大小写不一致。"""

    TERM_GROUPS = [
        ["心电图", "心电信号", "ECG"],
        ["心律失常", "心率失常"],
        ["房颤", "心房颤动", "AF"],
        ["敏感性", "灵敏度", "召回率", "sen", "sensitivity"],
        ["阳性预测值", "精确率", "ppv", "precision"],
        ["特异性", "spec", "specificity"],
        ["自监督学习", "SSL", "self-supervised learning"],
        ["微调", "finetune", "fine-tuning", "fine tuning"],
        ["线性探测", "linear probe", "linear probing"]
    ]

    def __init__(self, document_data: dict):
        self.document_data = document_data

    def check(self) -> list:
        issues = []
        issues.extend(self._check_term_consistency())
        issues.extend(self._check_duplicate_figure_numbers())
        issues.extend(self._check_duplicate_table_numbers())
        issues.extend(self._check_abbreviation_consistency())
        return issues

    def _check_term_consistency(self) -> list:
        issues = []
        full_text = "\n".join([p["text"] for p in self.document_data.get("paragraphs", [])])
        for group in self.TERM_GROUPS:
            appeared_terms = [term for term in group if term in full_text]
            if len(appeared_terms) >= 2:
                issues.append({
                    "type": "术语表达不一致",
                    "position": "全文",
                    "original": "、".join(appeared_terms),
                    "suggestion": f"检测到同一概念可能存在多种表述：{appeared_terms}。建议根据论文术语表统一表达。"
                })
        return issues

    def _check_duplicate_figure_numbers(self) -> list:
        issues = []
        number_map = defaultdict(list)
        for item in self.document_data.get("figure_captions", []):
            match = re.search(r"图\s*(\d+[-.]\d+)", item["text"])
            if match:
                number_map[match.group(1)].append(item)
        for number, items in number_map.items():
            if len(items) > 1:
                issues.append({
                    "type": "图编号重复",
                    "position": "；".join([self._position(i) for i in items]),
                    "original": f"图 {number}",
                    "suggestion": f"检测到“图 {number}”可能重复出现，建议检查图编号是否连续且唯一。"
                })
        return issues

    def _check_duplicate_table_numbers(self) -> list:
        issues = []
        number_map = defaultdict(list)
        for item in self.document_data.get("table_captions", []):
            match = re.search(r"表\s*(\d+[-.]\d+)", item["text"])
            if match:
                number_map[match.group(1)].append(item)
        for number, items in number_map.items():
            if len(items) > 1:
                issues.append({
                    "type": "表编号重复",
                    "position": "；".join([self._position(i) for i in items]),
                    "original": f"表 {number}",
                    "suggestion": f"检测到“表 {number}”可能重复出现，建议检查表编号是否连续且唯一。"
                })
        return issues

    def _check_abbreviation_consistency(self) -> list:
        issues = []
        paragraphs = self.document_data.get("paragraphs", [])
        abbreviations = ["ECG", "AF", "CNN", "SSL", "F1", "MIT-BIH", "SPH"]
        for abbr in abbreviations:
            variants = set()
            for item in paragraphs:
                matched = re.findall(abbr, item["text"], flags=re.IGNORECASE)
                variants.update(matched)
            if len(variants) >= 2:
                issues.append({
                    "type": "英文缩写大小写不一致",
                    "position": "全文",
                    "original": "、".join(variants),
                    "suggestion": f"检测到缩写“{abbr}”存在大小写不一致情况，建议全文统一。"
                })
        return issues

    @staticmethod
    def _position(item: dict) -> str:
        if "page" in item:
            return f"第 {item['page']} 页，文本序号 {item['index']}"
        return f"段落 {item['index']}"
