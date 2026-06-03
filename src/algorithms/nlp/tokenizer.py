import re
from collections import Counter

class Tokenizer:
    def __init__(self, dictionaries=None):
        self.dictionaries = dictionaries if dictionaries else {}
        self.tokens = []
        self.stopwords = {"the", "a", "an", "is", "are", "was", "were", "in", "on", "at", "to", "for", "with", "and", "or", "of", "it", "this", "that"}

    def tokenize(self, text, remove_stopwords=False):
        # Simple regex-based tokenization
        tokens = re.findall(r'\b\w+\b', text.lower())
        if remove_stopwords:
            tokens = [t for t in tokens if t not in self.stopwords]
        self.tokens = tokens
        return self.tokens

    def analyze(self):
        if not self.tokens:
            return {}
        
        counts = Counter(self.tokens)
        analysis = {
            "total_tokens": len(self.tokens),
            "unique_tokens": len(counts),
            "most_common": counts.most_common(10)
        }
        
        # Check against dictionaries
        dict_stats = {}
        for dict_name, word_set in self.dictionaries.items():
            overlap = [t for t in self.tokens if t in word_set]
            dict_stats[dict_name] = {
                "count": len(overlap),
                "percentage": (len(overlap) / len(self.tokens)) * 100 if self.tokens else 0
            }
        
        analysis["dictionary_stats"] = dict_stats
        return analysis
