
from typing import Literal
from pydantic import BaseModel, Field

class BugAnalysis(BaseModel):

    title: str = Field(
        description="A short title describing the bug"
    )

    category: Literal[
        "Frontend",
        "Backend",
        "Database",
        "Authentication",
        "Performance",
        "Network",
        "Security",
        "Other"
    ]

    severity: Literal[
        "Critical",
        "High",
        "Medium",
        "Low"
    ]

    priority: Literal[
        "P0",
        "P1",
        "P2",
        "P3"
    ]

    summary: str

    root_cause_hypotheses: list[str]

    reproduction_steps: list[str]

    debugging_suggestions: list[str]

    missing_information: list[str]

    confidence: int = Field(
        ge=1,
        le=5,
        description="AI self-assessed confidence from 1 to 5"
    )