import logging
import subprocess
import tempfile
import os
from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)


def _run_python(code: str, timeout: int = 300) -> dict:
    """Execute a Python script in a subprocess and capture output."""
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".py", delete=False, dir=settings.WORKFLOW_OUTPUT_DIR
    ) as f:
        f.write(code)
        script_path = f.name

    try:
        result = subprocess.run(
            ["python3", script_path],
            capture_output=True,
            text=True,
            timeout=timeout,
            env={**os.environ, "PYTHONUNBUFFERED": "1"},
        )
        return {
            "success": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "return_code": result.returncode,
        }
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "stdout": "",
            "stderr": f"Script timed out after {timeout}s",
            "return_code": -1,
        }
    finally:
        Path(script_path).unlink(missing_ok=True)


def _run_ansible(playbook_yaml: str, timeout: int = 600) -> dict:
    """Execute an Ansible playbook and capture output."""
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".yml", delete=False, dir=settings.WORKFLOW_OUTPUT_DIR
    ) as f:
        f.write(playbook_yaml)
        playbook_path = f.name

    try:
        result = subprocess.run(
            ["ansible-playbook", playbook_path, "--diff"],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return {
            "success": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "return_code": result.returncode,
        }
    except FileNotFoundError:
        return {
            "success": False,
            "stdout": "",
            "stderr": "ansible-playbook not found. Install ansible: pip install ansible",
            "return_code": -1,
        }
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "stdout": "",
            "stderr": f"Playbook timed out after {timeout}s",
            "return_code": -1,
        }
    finally:
        Path(playbook_path).unlink(missing_ok=True)


def _run_shell(command: str, timeout: int = 120) -> dict:
    """Execute a shell script and capture output."""
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".sh", delete=False, dir=settings.WORKFLOW_OUTPUT_DIR
    ) as f:
        f.write(f"#!/bin/bash\nset -euo pipefail\n\n{command}")
        script_path = f.name

    try:
        result = subprocess.run(
            ["bash", script_path],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return {
            "success": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "return_code": result.returncode,
        }
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "stdout": "",
            "stderr": f"Script timed out after {timeout}s",
            "return_code": -1,
        }
    finally:
        Path(script_path).unlink(missing_ok=True)


RUNNERS = {
    "python": _run_python,
    "ansible": _run_ansible,
    "shell": _run_shell,
}


def execute_workflow(workflow) -> None:
    """Execute all steps of a workflow sequentially."""
    from .models import Execution

    execution = Execution.objects.create(
        workflow=workflow,
        status=Execution.Status.RUNNING,
        started_at=timezone.now(),
        triggered_by="manual",
    )

    workflow.status = workflow.Status.RUNNING
    workflow.save(update_fields=["status"])

    step_results = []
    all_output = []
    failed = False

    for step in workflow.steps.all():
        if failed:
            step.status = step.Status.SKIPPED
            step.save(update_fields=["status"])
            step_results.append({
                "step_id": str(step.id),
                "name": step.name,
                "status": "skipped",
            })
            continue

        if step.requires_approval and workflow.status != workflow.Status.APPROVED:
            step.status = step.Status.SKIPPED
            step.save(update_fields=["status"])
            step_results.append({
                "step_id": str(step.id),
                "name": step.name,
                "status": "skipped",
                "reason": "Requires approval",
            })
            continue

        step.status = step.Status.RUNNING
        step.save(update_fields=["status"])

        runner = RUNNERS.get(step.step_type)
        if not runner:
            step.status = step.Status.FAILED
            step.save(update_fields=["status"])
            step_results.append({
                "step_id": str(step.id),
                "name": step.name,
                "status": "failed",
                "error": f"Unknown step type: {step.step_type}",
            })
            failed = True
            continue

        result = runner(step.action)
        step_output = f"=== Step {step.order}: {step.name} ===\n{result['stdout']}"
        all_output.append(step_output)

        if result["success"]:
            step.status = step.Status.COMPLETED
            step.save(update_fields=["status"])
            step_results.append({
                "step_id": str(step.id),
                "name": step.name,
                "status": "completed",
                "output": result["stdout"][:2000],
            })
        else:
            step.status = step.Status.FAILED
            step.save(update_fields=["status"])
            step_results.append({
                "step_id": str(step.id),
                "name": step.name,
                "status": "failed",
                "output": result["stdout"][:1000],
                "error": result["stderr"][:1000],
            })
            failed = True

    execution.step_results = step_results
    execution.output = "\n\n".join(all_output)
    execution.finished_at = timezone.now()

    if failed:
        execution.status = Execution.Status.FAILED
        execution.error = "One or more steps failed"
        workflow.status = workflow.Status.FAILED
    else:
        execution.status = Execution.Status.COMPLETED
        workflow.status = workflow.Status.COMPLETED

    execution.save()
    workflow.save(update_fields=["status"])

    return execution
