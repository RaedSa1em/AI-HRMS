from typing import Dict, Optional
from pydantic import BaseModel, Field


class InterviewEvaluationState(BaseModel):

    #inputs
    session_id: Optional[int] = None
    job_title: str = ""
    job_description: str = ""
    required_skills: str = ""
    screening_report: str = ""
    qa_pairs: str = ""

    #outputs
    evaluation_output: Dict = Field(default_factory=dict)