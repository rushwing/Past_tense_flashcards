from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class VerbItem(BaseModel):
    id: Optional[int] = None
    base_form: str
    past_tense: str
    type: str  # "regular" or "irregular"


class QuizRequest(BaseModel):
    verb_id: int
    is_correct: bool


class QuizResponse(BaseModel):
    verb_id: int
    base_form: str
    options: list[str]  # A, B, C, D
    correct_option: str  # The correct past tense string
