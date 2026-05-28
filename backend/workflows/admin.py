from django.contrib import admin
from .models import Workflow, Step, Execution


class StepInline(admin.TabularInline):
    model = Step
    extra = 0
    fields = ["order", "name", "step_type", "is_destructive", "status"]
    readonly_fields = ["status"]


@admin.register(Workflow)
class WorkflowAdmin(admin.ModelAdmin):
    list_display = ["name", "status", "is_destructive", "schedule", "created_at"]
    list_filter = ["status", "is_destructive"]
    search_fields = ["name", "description"]
    inlines = [StepInline]


@admin.register(Execution)
class ExecutionAdmin(admin.ModelAdmin):
    list_display = ["id", "workflow", "status", "triggered_by", "started_at", "finished_at"]
    list_filter = ["status", "triggered_by"]
