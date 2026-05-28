from rest_framework import serializers
from .models import Workflow, Step, Execution


class StepSerializer(serializers.ModelSerializer):
    class Meta:
        model = Step
        fields = [
            "id", "order", "name", "description", "step_type",
            "action", "is_destructive", "requires_approval",
            "config", "status",
        ]
        read_only_fields = ["id"]


class WorkflowListSerializer(serializers.ModelSerializer):
    step_count = serializers.IntegerField(source="steps.count", read_only=True)

    class Meta:
        model = Workflow
        fields = [
            "id", "name", "description", "status", "schedule",
            "is_destructive", "step_count", "created_at", "updated_at",
        ]


class WorkflowDetailSerializer(serializers.ModelSerializer):
    steps = StepSerializer(many=True, read_only=True)

    class Meta:
        model = Workflow
        fields = [
            "id", "name", "description", "status", "schedule",
            "is_destructive", "generated_code", "generated_playbook",
            "steps", "created_at", "updated_at",
        ]


class WorkflowCreateSerializer(serializers.Serializer):
    """Accepts natural language description and creates a full workflow via AI."""
    description = serializers.CharField(
        help_text="Natural language description of the workflow"
    )


class ExecutionSerializer(serializers.ModelSerializer):
    workflow_name = serializers.CharField(source="workflow.name", read_only=True)

    class Meta:
        model = Execution
        fields = [
            "id", "workflow", "workflow_name", "status",
            "started_at", "finished_at", "output", "error",
            "step_results", "triggered_by",
        ]
