import re
from django.db import transaction
from django.utils import timezone

from core.models import (
    InterviewQuestionSet,
    InterviewSession,
    ScreeningResult,
    InterviewAnswer,
)

class InterviewSessionService:

    @staticmethod
    def normalize_phone(raw: str) -> str:
        """Normalize phone numbers like 'whatsapp:+962 79-123 4567' to '+962791234567'."""
        if not raw:
            return ""
        cleaned = raw.strip()
        if cleaned.lower().startswith("whatsapp:"):
            cleaned = cleaned[len("whatsapp:") :].strip()
        cleaned = re.sub(r"[\s\-()]+", "", cleaned)
        if not cleaned:
            return ""
        if not cleaned.startswith("+"):
            cleaned = f"+{cleaned}"
        return cleaned

    @staticmethod
    def send_invite(candidate, job_position, hr_number: str = ""):
        """Create a session and return (session, invite_text)."""
        screening = (
            ScreeningResult.objects.filter(
                candidate=candidate,
                job_position=job_position,
            )
            .order_by("-generated_at")
            .first()
        )

        if screening is None:
            raise ValueError("Run screening first.")
        if screening.recommendation == ScreeningResult.Recommendation.REJECT:
            raise ValueError("Rejected candidates are not interviewed.")

        question_set = (
            InterviewQuestionSet.objects.filter(
                candidate=candidate,
                job_position=job_position,
            )
            .order_by("-generated_at")
            .first()
        )
        if question_set is None:
            raise ValueError("No interview question set found.")

        normalized_phone = InterviewSessionService.normalize_phone(candidate.phone)
        if not normalized_phone:
            raise ValueError("Candidate has no phone number.")

        has_active_session = InterviewSession.objects.filter(
            candidate=candidate,
            status__in=[
                InterviewSession.Status.INVITED,
                InterviewSession.Status.IN_PROGRESS,
            ],
        ).exists()
        if has_active_session:
            raise ValueError("An active interview session already exists for this candidate.")

        # Combine technical, behavioral, and follow-up questions into one ordered list with categories
        questions = []
        for q in question_set.technical_questions or []:
            questions.append({"category": "technical", "text": q})
        for q in question_set.behavioral_questions or []:
            questions.append({"category": "behavioral", "text": q})
        for q in question_set.follow_up_questions or []:
            questions.append({"category": "follow-up", "text": q})

        # Create the interview session in INVITED state starting at question index 0 with normalized phone numbers
        session = InterviewSession.objects.create(
            candidate=candidate,
            job_position=job_position,
            question_set=question_set,
            screening_result=screening,
            questions=questions,
            current_index=0,
            status=InterviewSession.Status.INVITED,
            candidate_number=normalized_phone,
            hr_number=InterviewSessionService.normalize_phone(hr_number) if hr_number else "",
        )

        first_question = questions[0]["text"]
        invite_text = (
            f"Hi {candidate.full_name}, you've been invited to a short written interview "
            f"for {job_position.title} ({len(questions)} questions). Reply START when you're ready."
        )

        return session, invite_text




    @staticmethod
    def find_active_session(from_number: str):
        """Return the invited/in_progress session for this phone, or None."""
        normalized = InterviewSessionService.normalize_phone(from_number)
        if not normalized:
            return None

        return (
            InterviewSession.objects.filter(
                candidate_number=normalized,
                status__in=[
                    InterviewSession.Status.INVITED,
                    InterviewSession.Status.IN_PROGRESS,
                ],
            )
            .order_by("-created_at")
            .first()
        )




    @staticmethod
    def record_reply(session, text: str) -> dict:
        """Handle one candidate message. Return {"reply": str, "finished": bool}."""
        if session.status not in (
            InterviewSession.Status.INVITED,
            InterviewSession.Status.IN_PROGRESS,
        ):
            return {"reply": "This interview is closed.", "finished": False}

        cleaned_text = (text or "").strip()

        # invited status
        if session.status == InterviewSession.Status.INVITED:
            if cleaned_text.upper() == "START":
                session.status = InterviewSession.Status.IN_PROGRESS
                session.started_at = timezone.now()
                session.save(update_fields=["status", "started_at"])
                return {
                    "reply": InterviewSessionService.format_question(session),
                    "finished": False,
                }
            return {
                "reply": "Reply START when you're ready.",
                "finished": False,
            }

        # in progress status
        if session.status == InterviewSession.Status.IN_PROGRESS:
            if not cleaned_text:
                return {
                    "reply": InterviewSessionService.format_question(session),
                    "finished": False,
                }

            questions = session.questions or []
            current_question = questions[session.current_index]

            with transaction.atomic():
                InterviewAnswer.objects.create(
                    session=session,
                    question_index=session.current_index + 1,
                    question_category=current_question.get("category", ""),
                    question_text=current_question.get("text", ""),
                    answer_text=cleaned_text,
                )
                session.current_index += 1

                if session.current_index >= len(questions):
                    session.status = InterviewSession.Status.COMPLETED
                    session.completed_at = timezone.now()
                    session.save(update_fields=["current_index", "status", "completed_at"])
                    return {
                        "reply": "Thank you, that's everything. HR will be in touch.",
                        "finished": True,
                    }

                session.save(update_fields=["current_index"])
                return {
                    "reply": InterviewSessionService.format_question(session),
                    "finished": False,
                }



    @staticmethod
    def format_question(session) -> str:
        """Format the current question as 'Question 3 of 12 (technical):\n<text>'."""
        questions = session.questions or []
        if not questions or session.current_index >= len(questions):
            return ""

        question = questions[session.current_index]
        question_number = session.current_index + 1
        total_questions = len(questions)
        category = question.get("category") or "general"
        text = question.get("text", "")
        return f"Question {question_number} of {total_questions} ({category}):\n{text}"



    
    @staticmethod
    def evaluate(session):
        if session.status != InterviewSession.Status.COMPLETED:
            raise ValueError(
                f"Cannot evaluate session #{session.id}: status is '{session.status}', "
                f"expected '{InterviewSession.Status.COMPLETED}'."
            )

        from core.flows.interview_evaluation.flow import InterviewEvaluationFlow

        InterviewEvaluationFlow().kickoff(session_id=session.id)
        session.refresh_from_db()
        return session.evaluations




    @staticmethod
    def format_evaluation_for_hr(session) -> str:
        evaluation = session.evaluations
        candidate_name = session.candidate.full_name
        job_title = session.job_position.title

        screening_score_text = (
            f"{session.screening_result.score}"
            if session.screening_result is not None
            else "N/A"
        )

        strengths_lines = (
            "\n".join(f"- {item}" for item in (evaluation.strengths or []))
            or "- None listed"
        )
        concerns_lines = (
            "\n".join(f"- {item}" for item in (evaluation.concerns or []))
            or "- None listed"
        )

        return (
            f"Candidate: {candidate_name}\n"
            f"Job: {job_title}\n"
            f"Screening Score: {screening_score_text}\n"
            f"Interview Score: {evaluation.interview_score}\n"
            f"Final Score: {evaluation.final_score}\n"
            f"Recommendation: {evaluation.get_final_recommendation_display()}\n\n"
            f"Summary:\n{evaluation.summary or 'No summary provided.'}\n\n"
            f"Strengths:\n{strengths_lines}\n\n"
            f"Concerns:\n{concerns_lines}"
        )