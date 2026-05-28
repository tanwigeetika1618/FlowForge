import uuid
from django.db import models


class Workflow(models.Model):
    """A workflow generated from a natural language description."""

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PENDING_APPROVAL = "pending_approval", "Pending Approval"
        APPROVED = "approved", "Approved"
        RUNNING = "running", "Running"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"
        CANCELLED = "cancelled", "Cancelled"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    description = models.TextField(help_text="Original natural language input")
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.DRAFT
    )
    schedule = models.CharField(
        max_length=100, blank=True, default="",
        help_text="Cron expression or human-readable schedule",
    )
    is_destructive = models.BooleanField(
        default=False,
        help_text="Whether this workflow contains destructive actions requiring approval",
    )
    generated_code = models.TextField(blank=True, default="")
    generated_playbook = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name


class Step(models.Model):
    """An individual step within a workflow."""

    class StepType(models.TextChoices):
        PYTHON = "python", "Python Script"
        ANSIBLE = "ansible", "Ansible Playbook"
        SHELL = "shell", "Shell Command"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        RUNNING = "running", "Running"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"
        SKIPPED = "skipped", "Skipped"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workflow = models.ForeignKey(
        Workflow, on_delete=models.CASCADE, related_name="steps"
    )
    order = models.PositiveIntegerField()
    name = models.CharField(max_length=200)
    description = models.TextField()
    step_type = models.CharField(
        max_length=10, choices=StepType.choices, default=StepType.PYTHON
    )
    action = models.TextField(help_text="The action to perform (code, command, etc.)")
    is_destructive = models.BooleanField(default=False)
    requires_approval = models.BooleanField(default=False)
    config = models.JSONField(
        default=dict, blank=True,
        help_text="Additional configuration (targets, credentials, etc.)",
    )
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PENDING
    )

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"Step {self.order}: {self.name}"


class Execution(models.Model):
    """A record of a workflow execution."""

    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        RUNNING = "running", "Running"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"
        CANCELLED = "cancelled", "Cancelled"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workflow = models.ForeignKey(
        Workflow, on_delete=models.CASCADE, related_name="executions"
    )
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.QUEUED
    )
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    output = models.TextField(blank=True, default="")
    error = models.TextField(blank=True, default="")
    step_results = models.JSONField(
        default=list, blank=True,
        help_text="Per-step execution results",
    )
    triggered_by = models.CharField(
        max_length=20, default="manual",
        help_text="manual, schedule, or api",
    )

    class Meta:
        ordering = ["-started_at"]

    def __str__(self):
        return f"Execution {self.id} ({self.status})"
