from django.urls import path
from . import views

urlpatterns = [
    # Signed webhooks: one address per organization and provider
    path(
        "webhooks/in/<uuid:pk>/",
        views.SignedWebhookView.as_view(),
        name="signed-webhook",
    ),
    path(
        "webhook-endpoints/",
        views.WebhookEndpointView.as_view(),
        name="webhook-endpoint-list",
    ),
    path(
        "webhook-endpoints/<uuid:pk>/",
        views.WebhookEndpointDetailView.as_view(),
        name="webhook-endpoint-detail",
    ),
    # Old API-key webhook receiver
    path(
        "webhooks/<str:source>/",
        views.WebhookReceiverView.as_view(),
        name="webhook-receiver",
    ),
    # Integration management
    path(
        "integrations/",
        views.IntegrationListCreateView.as_view(),
        name="integration-list",
    ),
    path(
        "integrations/<uuid:pk>/",
        views.IntegrationDetailView.as_view(),
        name="integration-detail",
    ),
    # Events
    path("events/", views.EventListView.as_view(), name="event-list"),
    path("events/<uuid:pk>/", views.EventDetailView.as_view(), name="event-detail"),
]
