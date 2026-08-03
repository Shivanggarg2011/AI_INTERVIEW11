from datetime import datetime

from pydantic import BaseModel, Field


class GenerateProblemRequest(BaseModel):
    category: str = Field(default="Arrays", description="e.g. Arrays, Dynamic Programming, Graphs, System Design")
    difficulty: str = Field(default="medium")
    topics: list[str] = Field(default_factory=list)
    interview_id: str | None = None


class VisibleTestCase(BaseModel):
    input: str
    expected_output: str


class ProblemOut(BaseModel):
    id: str
    title: str
    description: str
    category: str
    difficulty: str
    languages: list[str]
    starter_code: dict[str, str]
    visible_test_cases: list[VisibleTestCase]
    created_at: datetime

    model_config = {"from_attributes": True}


class SubmitCodeRequest(BaseModel):
    problem_id: str
    language: str
    source_code: str = Field(min_length=1)


class TestResultOut(BaseModel):
    is_hidden: bool
    passed: bool
    status_description: str
    actual_output: str | None = None
    stderr: str | None = None
    time_seconds: float | None = None


class AIEvaluationOut(BaseModel):
    correctness: float | None = None
    complexity: str | None = None
    code_quality: float | None = None
    edge_cases: list[str] = Field(default_factory=list)
    explanation: str | None = None


class SubmissionOut(BaseModel):
    id: str
    problem_id: str
    language: str
    status: str
    passed_count: int
    total_count: int
    test_results: list[TestResultOut]
    ai_evaluation: AIEvaluationOut
    created_at: datetime
