import re
import json
import os
from collections import Counter

class NLPExtraTools:
    def __init__(self):
        self.lexicons = {}
        self._load_dictionaries()

    def _load_dictionaries(self):
        # Path to dictionaries
        dict_path = "assets/dictionaries"
        if os.path.exists(dict_path):
            for file in os.listdir(dict_path):
                if file.endswith(".json"):
                    lang = file.split("_")[-1].split(".")[0]
                    try:
                        with open(os.path.join(dict_path, file), 'r', encoding='utf-8') as f:
                            self.lexicons[lang] = json.load(f)
                    except Exception:
                        continue
        
        # Fallback if no dictionaries found
        if not self.lexicons:
            self.lexicons["default"] = {
                "pozitiv": ["good", "great", "happy", "excelent", "bun"],
                "negativ": ["bad", "slow", "sad", "slab", "rău"]
            }

    def analyze_sentiment(self, text):
        words = re.findall(r'\b\w+\b', text.lower())
        
        pos_count = 0
        neg_count = 0
        
        # Check against all loaded dictionaries
        for lang, lexicon in self.lexicons.items():
            # Handle both RO and EN keys
            pos_keys = ["pozitiv", "positive"]
            neg_keys = ["negativ", "negative"]
            
            for pk in pos_keys:
                if pk in lexicon:
                    pos_count += sum(1 for w in words if w in lexicon[pk])
            for nk in neg_keys:
                if nk in lexicon:
                    neg_count += sum(1 for w in words if w in lexicon[nk])
        
        total = pos_count + neg_count
        if total == 0: return "Neutral", 0, 0
        
        score = (pos_count - neg_count) / total
        sentiment = "Pozitiv" if score > 0.1 else "Negativ" if score < -0.1 else "Neutral"
        return sentiment, pos_count, neg_count

    def summarize(self, text, num_sentences=2):
        sentences = re.split(r'(?<=[.!?]) +', text)
        if len(sentences) <= num_sentences:
            return text
            
        words = re.findall(r'\b\w+\b', text.lower())
        word_freq = Counter(words)
        
        sentence_scores = {}
        for sentence in sentences:
            for word in re.findall(r'\b\w+\b', sentence.lower()):
                if word in word_freq:
                    if sentence not in sentence_scores:
                        sentence_scores[sentence] = word_freq[word]
                    else:
                        sentence_scores[sentence] += word_freq[word]
        
        summarized = sorted(sentence_scores, key=sentence_scores.get, reverse=True)[:num_sentences]
        return " ".join(summarized)
