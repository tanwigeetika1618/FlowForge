import logging

from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view
from rest_framework.response import Response

from .models import Workflow, Step, Execution
from .serializers import (
    WorkflowListSerializer,
    WorkflowDetailSerializer,
    WorkflowCreateSerializer,
    StepSerializer,
    ExecutionSerializer,
)
from .ai_engine import parse_workflow, generate_step_code
from .executor import execute_workflow

logger = logging.getLogger(__name__)


class WorkflowViewSet(viewsets.ModelViewSet):
    queryset = Workflow.objects.all()

    def get_serializer_class(self):
        if self.action == "list":
            return WorkflowListSerializer
        if self.action == "create":
            return WorkflowCreateSerializer
        return WorkflowDetailSerializer

    def create(self, request):
        """Parse natural language into a structured workflow using AI."""
        serializer = WorkflowCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        description = serializer.validated_data["description"]

        try:
            parsed = parse_workflow(description)
        except Exception as e:
            logger.exception("AI parsing failed")
            return Response(
                {"error": f"Failed to parse workflow: {e}"},
                status=status.HTTP_422_UNPROCESSABLE_ENTITY,
            )

        workflow = Workflow.objects.create(
            name=parsed.get("name", "Untitled Workflow"),
            description=description,
            schedule=parsed.get("schedule", ""),
            is_destructive=parsed.get("is_destructive", False),
            status=Workflow.Status.DRAFT,
        )

        for step_data in parsed.get("steps", []):
            Step.objects.create(
                workflow=workflow,
                order=step_data["order"],
                name=step_data["name"],
                description=step_data.get("description", ""),
                step_type=step_data.get("step_type", "python"),
                action=step_data.get("action_description", ""),
                is_destructive=step_data.get("is_destructive", False),
                requires_approval=step_data.get("requires_approval", False),
                config=step_data.get("config", {}),
            )

        return Response(
            WorkflowDetailSerializer(workflow).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"])
    def generate_code(self, request, pk=None):
        """Generate executable code for all steps in the workflow."""
        workflow = self.get_object()

        for step in workflow.steps.all():
            try:
                code = generate_step_code(
                    step.name, step.description, step.step_type, step.config
                )
                step.action = code
                step.save(update_fields=["action"])
            except Exception as e:
                logger.exception(f"Code generation failed for step {step.name}")
                return Response(
                    {"error": f"Code generation failed for '{step.name}': {e}"},
                    status=status.HTTP_422_UNPROCESSABLE_ENTITY,
                )

        workflow.status = Workflow.Status.PENDING_APPROVAL
        workflow.save(update_fields=["status"])

        return Response(WorkflowDetailSerializer(workflow).data)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        """Approve a workflow for execution."""
        workflow = self.get_object()
        workflow.status = Workflow.Status.APPROVED
        workflow.save(update_fields=["status"])
        return Response(WorkflowDetailSerializer(workflow).data)

    @action(detail=True, methods=["post"])
    def execute(self, request, pk=None):
        """Execute an approved workflow."""
        workflow = self.get_object()

        if workflow.status not in (Workflow.Status.APPROVED, Workflow.Status.COMPLETED, Workflow.Status.FAILED):
            return Response(
                {"error": f"Cannot execute workflow in '{workflow.status}' state. Approve it first."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        has_code = all(step.action.strip() for step in workflow.steps.all())
        if not has_code:
            return Response(
                {"error": "Generate code first before executing."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            execution = execute_workflow(workflow)
        except Exception as e:
            logger.exception("Workflow execution failed")
            return Response(
                {"error": f"Execution failed: {e}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        return Response(ExecutionSerializer(execution).data)


class ExecutionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Execution.objects.select_related("workflow").all()
    serializer_class = ExecutionSerializer
    filterset_fields = ["workflow", "status"]


@api_view(["GET"])
def dashboard_stats(request):
    """Quick stats for the dashboard."""
    return Response({
        "total_workflows": Workflow.objects.count(),
        "active_workflows": Workflow.objects.filter(
            status__in=["running", "approved"]
        ).count(),
        "total_executions": Execution.objects.count(),
        "successful_executions": Execution.objects.filter(
            status="completed"
        ).count(),
        "failed_executions": Execution.objects.filter(
            status="failed"
        ).count(),
    })
