import re


class TypoCheckAgent:
    """错别字与语句检查 Agent：本地规则检查，不依赖外部 API。"""

    COMMON_TYPOS = {
        "帐户": "账户",
        "登陆": "登录",
        "其它": "其他",
        "做为": "作为",
        "即使是": "即使",
        "截止目前": "截至目前",
        "截止到": "截至",
        "藉由": "借由",
        "帐号": "账号",
        "针对于": "针对",
        "首先第一": "首先",
        "目前来说": "目前",
        "由于因为": "由于/因为二者保留其一",
        "更加优于": "优于",
        "比较优于": "优于",
        "较为优秀": "较好/表现较优",
        "有着": "具有",
        "进行分析了": "进行了分析",
        "可以能够": "能够/可以二者保留其一",
        "本文中": "本文",
    }

    COLLOQUIAL_EXPRESSIONS = ["很大程度上", "非常好", "特别好", "比较好", "很明显", "我们可以看到", "大家都知道", "总的来说"]

    def __init__(self, document_data: dict):
        self.document_data = document_data

    def check(self) -> list:
        issues = []
        for item in self.document_data.get("paragraphs", []):
            text = item["text"]
            issues.extend(self._check_common_typos(item, text))
            issues.extend(self._check_repeated_words(item, text))
            issues.extend(self._check_colloquial_expressions(item, text))
            issues.extend(self._check_redundant_expressions(item, text))
            issues.extend(self._check_english_spacing(item, text))
        return issues

    def _check_common_typos(self, item: dict, text: str) -> list:
        issues = []
        for wrong, correct in self.COMMON_TYPOS.items():
            if wrong in text:
                issues.append({
                    "type": "疑似错别字或不规范表达",
                    "position": self._position(item),
                    "original": text,
                    "suggestion": f"疑似存在“{wrong}”，建议修改为“{correct}”。"
                })
        return issues

    def _check_repeated_words(self, item: dict, text: str) -> list:
        issues = []
        for pattern in [r"(的){2,}", r"(了){2,}", r"(和){2,}", r"(是){2,}", r"(在){2,}", r"(通过){2,}"]:
            if re.search(pattern, text):
                issues.append({
                    "type": "重复用词",
                    "position": self._position(item),
                    "original": text,
                    "suggestion": "检测到疑似重复用词，建议检查是否存在误输入或表达冗余。"
                })
        match = re.search(r"([\u4e00-\u9fff]{2,4})\1", text)
        if match:
            issues.append({
                "type": "疑似重复词语",
                "position": self._position(item),
                "original": text,
                "suggestion": f"检测到疑似重复词语“{match.group(0)}”，建议人工确认。"
            })
        return issues

    def _check_colloquial_expressions(self, item: dict, text: str) -> list:
        issues = []
        for expr in self.COLLOQUIAL_EXPRESSIONS:
            if expr in text:
                issues.append({
                    "type": "口语化表达",
                    "position": self._position(item),
                    "original": text,
                    "suggestion": f"“{expr}”略显口语化，建议替换为更学术化的表述。"
                })
        return issues

    def _check_redundant_expressions(self, item: dict, text: str) -> list:
        issues = []
        redundant_patterns = {
            "进行.*?的分析": "可简化为“分析……”或“对……进行分析”。",
            "具有.*?的特点": "可视语境简化为“具有……”或“表现出……特点”。",
            "在.*?过程中": "可检查是否存在表达冗余。",
            "从.*?角度出发": "可简化为“从……角度”。"
        }
        for pattern, suggestion in redundant_patterns.items():
            if re.search(pattern, text):
                issues.append({
                    "type": "疑似冗余表达",
                    "position": self._position(item),
                    "original": text,
                    "suggestion": suggestion
                })
        return issues

    def _check_english_spacing(self, item: dict, text: str) -> list:
        issues = []
        if re.search(r"[A-Za-z][\u4e00-\u9fff]", text) or re.search(r"[\u4e00-\u9fff][A-Za-z]", text):
            issues.append({
                "type": "中英文间距问题",
                "position": self._position(item),
                "original": text,
                "suggestion": "建议检查中文与英文缩写之间是否需要添加空格，例如“ECG 信号”“F1 值”。"
            })
        return issues

    @staticmethod
    def _position(item: dict) -> str:
        if "page" in item:
            return f"第 {item['page']} 页，文本序号 {item['index']}"
        return f"段落 {item['index']}"
