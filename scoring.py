from typing import Literal

from pydantic import BaseModel, Field

Category = Literal["required", "preferred", "experience", "education"]

WEIGHTS = {"required": 50, "preferred": 20, "experience": 15, "education": 15}
POINTS = {"matched": 1, "partially matched": 0.5, "not evidenced": 0}
CATEGORY_LABELS = {
    "required": "Required skills",
    "preferred": "Preferred skills",
    "experience": "Experience",
    "education": "Education",
}


class RequirementMatch(BaseModel):
    requirement: str
    category: Category
    status: Literal["matched", "partially matched", "not evidenced"]
    evidence: str | None
    explanation: str = Field(min_length=1)


class CategoryScores(BaseModel):
    required: float | None = Field(ge=0, le=100)
    preferred: float | None = Field(ge=0, le=100)
    experience: float | None = Field(ge=0, le=100)
    education: float | None = Field(ge=0, le=100)


class MatchResult(BaseModel):
    score: float = Field(ge=0, le=100)
    categories: CategoryScores
    matches: list[RequirementMatch]
    recommendations: list[str]


def weighted_scores(matches: list[RequirementMatch]) -> tuple[float, CategoryScores]:
    category_scores = {}
    weighted_total = 0.0
    applicable_weight = 0
    for category, weight in WEIGHTS.items():
        points = [POINTS[match.status] for match in matches if match.category == category]
        category_scores[category] = None
        if points:
            percent = 100 * sum(points) / len(points)
            category_scores[category] = round(percent, 1)
            weighted_total += percent * weight
            applicable_weight += weight

    if not applicable_weight:
        raise ValueError("The job description contains no usable scoring requirements.")

    return round(weighted_total / applicable_weight, 1), CategoryScores(**category_scores)
