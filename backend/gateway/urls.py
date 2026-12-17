from django.urls import path

from . import views

urlpatterns = [
    path("client-metadata.json", views.ClientMetadataView.as_view()),
    path("catalog/", views.CatalogView.as_view()),
    path("servers/", views.ServerListView.as_view()),
    path("servers/<uuid:pk>/", views.ServerDetailView.as_view()),
    path("servers/<uuid:pk>/app/", views.OAuthAppView.as_view()),
    path("servers/<uuid:pk>/connection/", views.ConnectionView.as_view()),
    path("servers/<uuid:pk>/alert-account/", views.AlertAccountView.as_view()),
    path("servers/<uuid:pk>/test/", views.TestView.as_view()),
    path("servers/<uuid:pk>/sync-tools/", views.SyncToolsView.as_view()),
    path("servers/<uuid:pk>/tools/", views.ToolListView.as_view()),
    path("servers/<uuid:pk>/tools/review/", views.BulkReviewView.as_view()),
    path("oauth/callback/", views.CallbackView.as_view()),
    path("tools/<uuid:pk>/", views.ToolDetailView.as_view()),
    path("tools/<uuid:pk>/call/", views.ToolCallView.as_view()),
    path("audit/", views.AuditView.as_view()),
    path("audit/verify/", views.AuditVerifyView.as_view()),
]
