from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"workflows", views.WorkflowViewSet)
router.register(r"executions", views.ExecutionViewSet)

urlpatterns = [
    path("", include(router.urls)),
    path("stats/", views.dashboard_stats, name="dashboard-stats"),
]
