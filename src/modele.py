"""Data models for RAG datasets and retrieval results."""


import uuid
from typing_extensions import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictModel(BaseModel):
    """Reject input fields that are not declared in the model."""

    model_config = ConfigDict(extra="forbid")


class MinimalSource(StrictModel):
    """Locate a passage using a file path and character offsets.

    The start is included; the end is excluded:
    passage = file_text[first_character_index:last_character_index]
    """

    file_path: str
    first_character_index: int = Field(ge=0)
    last_character_index: int = Field(ge=0)

    @model_validator(mode="after")
    def validate_span(self) -> Self:
        """Require a nonempty range of at most 2,000 characters.

        Returns:
            The validated source instance.

        Raises:
            ValueError: If the span is empty, reversed, or too long.
        """

        span_length = self.last_character_index - self.first_character_index

        if span_length == 0:
            raise ValueError("The source range cannot be empty")

        if span_length < 0:
            raise ValueError(
                "last_character_index must be greater than "
                "first_character_index"
            )

        if span_length > 2000:
            raise ValueError(
                "A source cannot contain more than 2000 characters"
            )

        return self


class UnansweredQuestion(StrictModel):
    """Represent an input question."""

    question_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    question: str


class AnsweredQuestion(UnansweredQuestion):
    """Represent a question with an answer and supporting sources."""

    model_config = ConfigDict(extra="ignore")
    sources: list[MinimalSource]
    answer: str


class RagDataset(StrictModel):
    """Hold answered questions, unanswered questions, or both."""

    rag_questions: list[AnsweredQuestion | UnansweredQuestion]


