# app/schemas/conversation.py
import uuid
from typing import Literal

from pydantic import BaseModel, ConfigDict, model_validator

from app.core.levels import DEFAULT_LEVEL, Level
from app.schemas.correction import GrammarVerdict


class ChatMessageIn(BaseModel):
    role: Literal["user", "partner"]
    text: str


class CustomScenarioIn(BaseModel):
    # Learner-written setup. Length caps live in Settings and are enforced in
    # the service, so there is one source of truth for the numbers.
    situation: str
    formality: Literal["du", "Sie"]
    partner_role: str | None = None
    user_role: str | None = None


class TurnRequest(BaseModel):
    scenario_id: str | None = None
    custom: CustomScenarioIn | None = None
    history: list[ChatMessageIn] = []
    level: Level = DEFAULT_LEVEL

    @model_validator(mode="after")
    def _exactly_one_scenario_source(self):
        if (self.scenario_id is None) == (self.custom is None):
            raise ValueError("Send exactly one of scenario_id or custom.")
        return self


class ChipRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    de: str
    en: str


class CorrectionRead(BaseModel):
    verdict: GrammarVerdict
    corrected_text: str | None = None
    note: str | None = None


class TurnResponse(BaseModel):
    partner_reply: str
    correction: CorrectionRead | None = None
    chips: list[ChipRead]


class ScenarioRead(BaseModel):
    id: str
    title: str