from rest_framework import serializers
from core.models import InterviewSession, InterviewAnswer, AnswerEvaluation


class InterviewAnswerSerializer(serializers.ModelSerializer):
    order = serializers.IntegerField(source="question_index", read_only=True)
    category = serializers.CharField(source="question_category", read_only=True)

    class Meta:
        model = InterviewAnswer
        fields = [
            "id",
            "order",
            "category",
            "question_text",
            "answer_text",
            "answered_at",
        ]
        read_only_fields = fields


class AnswerEvaluationSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnswerEvaluation
        fields = "__all__"
        read_only_fields = [f.name for f in AnswerEvaluation._meta.fields]


class InterviewSessionSerializer(serializers.ModelSerializer):
    answers = InterviewAnswerSerializer(many=True, read_only=True)
    evaluation = AnswerEvaluationSerializer(source="evaluations", read_only=True)

    class Meta:
        model = InterviewSession
        fields = [
            "id",
            "candidate",
            "job_position",
            "status",
            "current_index",
            "created_at",
            "answers",
            "evaluation",
        ]
        read_only_fields = [
            "id",
            "status",
            "current_index",
            "created_at",
            "answers",
            "evaluation",
        ]


class SendInterviewSerializer(serializers.Serializer):
    candidate_id = serializers.IntegerField()
    job_position_id = serializers.IntegerField()


class RecordAnswerSerializer(serializers.Serializer):
    text = serializers.CharField(allow_blank=True)