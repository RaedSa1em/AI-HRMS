import json
import logging

from crewai.flow import Flow, start

from core.crews import AnswerEvaluationCrew
from core.models import AnswerEvaluation, InterviewSession
from core.utils import parse_json_output

from .schema import InterviewEvaluationState

logger = logging.getLogger(__name__)

VALID_RECOMMENDATIONS = {"hire", "hold", "reject"}


class InterviewEvaluationFlow(Flow[InterviewEvaluationState]):

    @start()
    async def evaluate_answers(self):
        result = await (
            AnswerEvaluationCrew().crew().kickoff_async(
                inputs={
                    "job_title": self.state.job_title,
                    "job_description": self.state.job_description,
                    "required_skills": self.state.required_skills,
                    "screening_report": self.state.screening_report,
                    "qa_pairs": self.state.qa_pairs,
                }
            )
        )
        try:
            self.state.evaluation_output = parse_json_output(result.raw)
        except json.JSONDecodeError as exc:
            logger.error(
                "Failed to parse AnswerEvaluationCrew output for session %s: %s",
                self.state.session_id,
                exc,
            )
            self.state.evaluation_output = {"error": str(exc)}
        return self.state.evaluation_output

    def _persist(self, session):
        report = self.state.evaluation_output or {}
        if "error" in report or "interview_score" not in report:
            raise ValueError(
                f"Invalid evaluation output for session {session.id}: "
                f"{report.get('error', 'missing interview_score')}"
            )

        interview_score = float(report["interview_score"])
        interview_score = max(0.0, min(100.0, interview_score))

        if session.screening_result is not None:
            screening_score = float(session.screening_result.score)
            final_score = round(0.4 * screening_score + 0.6 * interview_score, 1)
        else:
            final_score = round(interview_score, 1)

        recommendation = str(report.get("recommendation", "hold")).lower().strip()
        if recommendation not in VALID_RECOMMENDATIONS:
            recommendation = AnswerEvaluation.Recommendation.HOLD

        evaluation, _ = AnswerEvaluation.objects.update_or_create(
            session=session,
            defaults={
                "interview_score": interview_score,
                "final_score": final_score,
                "final_recommendation": recommendation,
                "per_answer": report.get("answers", []),
                "strengths": report.get("strengths", []),
                "concerns": report.get("concerns", []),
                "summary": report.get("summary", ""),
                "raw_report": report,
            },
        )

        session.status = "evaluated"
        session.save(update_fields=["status"])

        return evaluation

    def kickoff(self, session_id):
        session = InterviewSession.objects.select_related(
            "job_position", "screening_result"
        ).get(pk=session_id)

        job = session.job_position
        self.state.session_id = session.id
        self.state.job_title = job.title
        self.state.job_description = job.description
        self.state.required_skills = ", ".join(job.required_skills or [])

        if session.screening_result and session.screening_result.raw_report:
            self.state.screening_report = json.dumps(session.screening_result.raw_report)
        else:
            self.state.screening_report = ""

        qa_blocks = []
        for ans in session.answers.all():
            qa_blocks.append(
                f"Q{ans.question_index} ({ans.question_category}): {ans.question_text}\nA{ans.question_index}: {ans.answer_text}"
            )
        self.state.qa_pairs = "\n\n".join(qa_blocks)

        super().kickoff()
        return self._persist(session)