from datetime import datetime
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field


class ScoreConfig(BaseModel):
    qualification_threshold: int = 0


class ICPConfig(BaseModel):
    name: str
    version: int
    description: str
    criteria: list[str] = Field(default_factory=list)
    disqualifiers: list[str] = Field(default_factory=list)
    score: ScoreConfig = Field(default_factory=ScoreConfig)


class AccountInput(BaseModel):
    name: str
    domain: str | None = None
    source_url: str | None = None
    discovery_query: str | None = None


class IngestResult(BaseModel):
    accounts: list[AccountInput]
    source_row_count: int
    duplicate_count: int


class PipelineRun(BaseModel):
    id: str
    input_path: Path
    icp_path: Path
    status: Literal["ingested"]
    created_at: datetime
    account_count: int
    duplicate_count: int


class AccountRecord(BaseModel):
    id: str
    run_id: str
    name: str
    domain: str | None
    source_url: str | None
    discovery_query: str | None
    created_at: datetime


class RunSummary(BaseModel):
    run_id: str
    status: Literal["ingested"]
    account_count: int
    duplicate_count: int
    input_path: Path
    icp_path: Path
    db_path: Path
