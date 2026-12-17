"""Sentiment engine: local transformers model if present, else lexicon rules."""
import math
import os
import re
import sys
from dataclasses import dataclass

import config


@dataclass
class Result:
    text: str
    label: str
    polarity: float    # -1 (negative) to +1 (positive)
    confidence: float  # 0 to 1 (heuristic for the lexicon engine)


def label_for(polarity, threshold):
    if polarity >= threshold:
        return "POSITIVE"
    if polarity <= -threshold:
        return "NEGATIVE"
    return "NEUTRAL"


def lexicon_polarity(text):
    text = text.lower().replace("\u2019", "'")
    parts = re.split(r"\b(?:but|however)\b", text)
    total = 0.0
    for index, part in enumerate(parts):
        # In "X but Y", Y usually carries the real opinion
        weight = 1.0 if len(parts) == 1 else (0.5 if index == 0 else 1.5)
        for clause in re.split(r"[.,;:!?]+", part):
            tokens = re.findall(r"[a-z']+", clause)
            for i, token in enumerate(tokens):
                score = config.LEXICON.get(token)
                if score is None:
                    continue
                before = tokens[max(0, i - 3):i]
                if before:
                    score *= config.INTENSIFIERS.get(before[-1], 1.0)
                if config.NEGATORS.intersection(before):
                    score *= -0.75
                total += score * weight
    return total / math.sqrt(total * total + 4)  # squash into (-1, 1)


class SentimentAnalyzer:
    def __init__(self, engine="auto"):
        """engine: 'auto', 'lexicon' or 'transformers'."""
        self._pipe = None
        if engine != "lexicon":
            self._pipe = self._load_model(verbose=engine == "transformers")
        self.engine = "transformers" if self._pipe else "lexicon"

    @staticmethod
    def _load_model(verbose):
        os.environ["HF_HUB_OFFLINE"] = "1"  # never touch the network
        try:
            from transformers import (AutoModelForSequenceClassification,
                                      AutoTokenizer, pipeline)
            options = {"local_files_only": True}
            model = AutoModelForSequenceClassification.from_pretrained(
                config.MODEL_NAME, **options)
            tokenizer = AutoTokenizer.from_pretrained(config.MODEL_NAME, **options)
            return pipeline("sentiment-analysis", model=model, tokenizer=tokenizer)
        except Exception as error:  # missing library, model or backend
            if verbose:
                print(f"Model unavailable ({type(error).__name__}); "
                      "using lexicon.", file=sys.stderr)
            return None

    def analyze(self, text):
        if not text.strip():
            return Result(text, "NEUTRAL", 0.0, 0.0)
        if self._pipe:
            try:
                out = self._pipe(text, truncation=True)[0]
                sign = 1 if out["label"].upper() == "POSITIVE" else -1
                polarity = sign * (2 * out["score"] - 1)
                label = label_for(polarity, config.MODEL_THRESHOLD)
                confidence = 1 - abs(polarity) if label == "NEUTRAL" else out["score"]
                return Result(text, label, polarity, confidence)
            except Exception as error:
                print(f"Model failed ({error}); using lexicon.", file=sys.stderr)
                self._pipe, self.engine = None, "lexicon"
        polarity = lexicon_polarity(text)
        label = label_for(polarity, config.LEXICON_THRESHOLD)
        confidence = 1 - abs(polarity) if label == "NEUTRAL" else abs(polarity)
        return Result(text, label, polarity, confidence)
