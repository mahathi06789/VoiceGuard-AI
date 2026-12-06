from pydantic import BaseModel, Field, field_validator
from typing import Literal

class Turn(BaseModel):
    role: Literal["agent", "customer"]
    text: str = Field(min_length=1, max_length=10000)

class AuditRequest(BaseModel):
    call_id: str = Field(min_length=1, max_length=128, pattern=r"^[A-Za-z0-9_.:-]+$")
    transcript: list[Turn] = Field(min_length=1, max_length=500)

    @field_validator("transcript")
    @classmethod
    def at_least_one_agent_turn(cls, value):
        if not any(turn.role == "agent" for turn in value):
            raise ValueError("Transcript must contain at least one agent turn")
        return value
