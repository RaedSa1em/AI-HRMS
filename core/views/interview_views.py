import logging

from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from ..models import Candidate, JobPosition, InterviewSession
from ..serializers.hr_serializers import (
    SendInterviewSerializer,
    RecordAnswerSerializer,
    InterviewSessionSerializer,
    AnswerEvaluationSerializer,
)
from ..services.interview_session_service import InterviewSessionService
from ..services.whatsapp import WhatsAppService

logger = logging.getLogger(__name__)


@api_view(["POST"])
def send_interview(request):
    serializer = SendInterviewSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    candidate_id = serializer.validated_data["candidate_id"]
    job_position_id = serializer.validated_data["job_position_id"]

    try:
        candidate = Candidate.objects.get(pk=candidate_id)
    except Candidate.DoesNotExist:
        return Response(
            {"error": "Candidate not found."},
            status=status.HTTP_404_NOT_FOUND,
        )

    try:
        job = JobPosition.objects.get(pk=job_position_id)
    except JobPosition.DoesNotExist:
        return Response(
            {"error": "Job position not found."},
            status=status.HTTP_404_NOT_FOUND,
        )

    try:
        session, invite_text = InterviewSessionService.send_invite(candidate, job)
    except ValueError as exc:
        return Response(
            {"error": str(exc)},
            status=status.HTTP_400_BAD_REQUEST,
        )
    except Exception as exc:
        logger.exception("Unexpected error in send_interview")
        return Response(
            {"error": f"Failed to create interview session: {exc}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    # i should return to this block later...
    payload = {
        "session": InterviewSessionSerializer(session).data,
        "invite_text": invite_text,
    }

    try:
        whatsapp = WhatsAppService()
        if whatsapp.can_send():
            whatsapp.send("whatsapp:" + session.candidate_number, invite_text)
    except Exception as exc:
        logger.warning("WhatsApp invite delivery failed: %s", exc)
        payload["warning"] = f"Invite not delivered: {exc}"

    return Response(payload, status=status.HTTP_201_CREATED)
    #...

@api_view(["GET"])
def interview_session_detail(request, pk):
    try:
        session = (
            InterviewSession.objects.select_related("candidate", "job_position", "evaluations")
            .prefetch_related("answers")
            .get(pk=pk)
        )
    except InterviewSession.DoesNotExist:
        return Response(
            {"error": "Interview session not found."},
            status=status.HTTP_404_NOT_FOUND,
        )

    serializer = InterviewSessionSerializer(session)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(["POST"])
def record_answer(request, pk):
    try:
        session = InterviewSession.objects.get(pk=pk)
    except InterviewSession.DoesNotExist:
        return Response(
            {"error": "Interview session not found."},
            status=status.HTTP_404_NOT_FOUND,
        )

    serializer = RecordAnswerSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    try:
        result = InterviewSessionService.record_reply(session, serializer.validated_data["text"])
        session.refresh_from_db()
    except ValueError as exc:
        return Response(
            {"error": str(exc)},
            status=status.HTTP_400_BAD_REQUEST,
        )
    except Exception as exc:
        logger.exception("Unexpected error in record_answer")
        return Response(
            {"error": f"Failed to record answer: {exc}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return Response(
        {
            "reply": result.get("reply"),
            "finished": result.get("finished", session.status == InterviewSession.Status.COMPLETED),
            "status": session.status,
        },
        status=status.HTTP_200_OK,
    )


@api_view(["POST"])
def evaluate_interview(request, pk):
    try:
        session = InterviewSession.objects.get(pk=pk)
    except InterviewSession.DoesNotExist:
        return Response(
            {"error": "Interview session not found."},
            status=status.HTTP_404_NOT_FOUND,
        )

    try:
        evaluation = InterviewSessionService.evaluate(session)
    except ValueError as exc:
        return Response(
            {"error": str(exc)},
            status=status.HTTP_400_BAD_REQUEST,
        )
    except Exception as exc:
        logger.exception("Unexpected error in evaluate_interview")
        return Response(
            {"error": f"Failed to evaluate interview: {exc}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    serializer = AnswerEvaluationSerializer(evaluation)
    return Response(serializer.data, status=status.HTTP_201_CREATED)