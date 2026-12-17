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
    path("slack-users/", views.SlackUserView.as_view(), name="slack-user-list"),
    path(
        "slack-users/<uuid:pk>/",
        views.SlackUserDetailView.as_view(),
        name="slack-user-detail",
    ),
    # Events
    path(
        "webhook-endpoints/<uuid:pk>/test/",
        views.TestAlertView.as_view(),
        name="webhook-test-alert",
    ),
    path("events/", views.EventListView.as_view(), name="event-list"),
    path("events/<uuid:pk>/", views.EventDetailView.as_view(), name="event-detail"),
]
