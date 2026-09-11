"""Generate grounded answers with a local language model."""

from typing import Any
from pathlib import Path

from tqdm import tqdm
from transformers import pipeline

from .file_reader import read_source_file
from .modele import (
    MinimalSource,
    UnansweredQuestion,
    StudentSearchResults,
    StudentSearchResultsAndAnswer,
    MinimalAnswer,
)
from .retrieval import Retrieval


class Answer:
    """Generate grounded answers from retrieved source passages."""

    def __init__(self, model_name: str = "Qwen/Qwen3-0.6B") -> None:
        """Initialize the text generation pipeline.

        Args:
            model_name: Hugging Face model ID or local model directory.
        """
        self.pipe: Any = pipeline("text-generation", model=model_name)

    def generate(self, question: UnansweredQuestion, context: str) -> str:
        """Answer from cited context or abstain when evidence is empty.

        Args:
            question: Input question, including its preserved identifier.
            context: Numbered evidence passages to supply to the model.

        Returns:
            Generated answer text, or an insufficient-evidence message.
        """
        if not context.strip() or not question.question.strip():
            return "Insufficient retrieved evidence."

        messages = [
            {
