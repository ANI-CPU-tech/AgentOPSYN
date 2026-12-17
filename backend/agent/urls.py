from django.urls import path
from . import views

urlpatterns = [
    path("query/", views.QueryView.as_view(), name="query"),
    path("usage/", views.UsageView.as_view(), name="usage"),
    path("query/history/", views.QueryHistoryView.as_view(), name="query-history"),
    path("query/waiting/", views.WaitingQuestionsView.as_view(), name="query-waiting"),
    path("query/<uuid:pk>/", views.QueryDetailView.as_view(), name="query-detail"),
    path("query/<uuid:pk>/cancel/", views.CancelQueryView.as_view()),
    path(
        "query/<uuid:pk>/tools/<uuid:request_id>/",
        views.ToolRequestView.as_view(),
        name="query-tool-request",
    ),
    path("alerts/", views.AlertRunListView.as_view()),
    path("alerts/<uuid:pk>/", views.AlertRunDetailView.as_view()),
    path(
        "query/<uuid:pk>/generate-runbook/",
        views.GenerateRunbookFromQueryView.as_view(),
        name="query-generate-runbook",
    ),
]
