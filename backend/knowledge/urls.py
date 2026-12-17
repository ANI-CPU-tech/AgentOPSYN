from django.urls import path
from . import views

urlpatterns = [
    path(
        "embeddings/search/", views.SemanticSearchView.as_view(), name="semantic-search"
    ),
    path("embeddings/ingest/", views.ManualIngestView.as_view(), name="manual-ingest"),
    path("knowledge/documents/", views.DocumentListView.as_view()),
    path("knowledge/documents/<uuid:pk>/", views.DocumentDetailView.as_view()),
]
