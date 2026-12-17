from django.urls import path
from . import views

urlpatterns = [
    path("register/", views.RegisterView.as_view(), name="auth-register"),
    path("login/", views.LoginView.as_view(), name="auth-login"),
    path("logout/", views.LogoutView.as_view(), name="auth-logout"),
    path("token/refresh/", views.RefreshView.as_view(), name="token-refresh"),
    path("me/", views.MeView.as_view(), name="auth-me"),
    path("api-keys/", views.APIKeyListCreateView.as_view(), name="apikey-list-create"),
    path("api-keys/<uuid:pk>/", views.APIKeyRevokeView.as_view(), name="apikey-revoke"),
    path("invites/", views.InviteListCreateView.as_view(), name="invite-list"),
    path("invites/<uuid:pk>/", views.InviteDetailView.as_view(), name="invite-detail"),
    path("teams/", views.TeamListCreateView.as_view(), name="team-list-create"),
    path("users/", views.MemberListView.as_view(), name="member-list"),
    path("users/<uuid:pk>/", views.MemberDetailView.as_view(), name="member-detail"),
    path("users/<uuid:pk>/reset-link/", views.ResetLinkView.as_view(), name="member-reset-link"),
    path("password/", views.ChangePasswordView.as_view(), name="change-password"),
    path("password/reset/", views.ResetPasswordView.as_view(), name="reset-password"),
    path(
        "users/<uuid:user_id>/team/",
        views.AssignUserTeamView.as_view(),
        name="assign-team",
    ),
]
