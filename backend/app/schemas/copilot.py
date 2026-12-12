from typing import Optional
from pydantic import BaseModel, Field, field_validator


class CopilotRequest(BaseModel):
    customer_id: Optional[int] = None
    ticket_id: Optional[int] = None
    question: str


class CopilotInsightsRequest(BaseModel):
    ticket_number: str


class AIAssistantRequest(BaseModel):
    feature: str = Field(min_length=1, max_length=64)
    customer_id: Optional[int] = None
    ticket_id: Optional[int] = None
    order_id: Optional[int] = None
    question: str = Field(min_length=1, max_length=4000)

    @field_validator("question")
    @classmethod
    def question_must_contain_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Question must contain natural-language text.")
        return cleaned

    @field_validator("feature")
    @classmethod
    def normalize_feature(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not cleaned:
            raise ValueError("Feature must not be blank.")
        return cleaned
