class GatewayError(Exception):
    """Safe to show to the user. Never put tokens or raw server replies in it."""

    status_code = 400
    code = "gateway_error"

    def __init__(self, message, code=None):
        super().__init__(message)
        if code:
            self.code = code


class NotAllowed(GatewayError):
    status_code = 403
    code = "not_allowed"


class NeedsApproval(GatewayError):
    status_code = 403
    code = "needs_approval"


class NeedsSignIn(GatewayError):
    status_code = 409
    code = "needs_sign_in"


class NeedsClientDetails(GatewayError):
    status_code = 409
    code = "needs_client_details"


class ServerUnavailable(GatewayError):
    status_code = 502
    code = "server_unavailable"


class PolicyUnavailable(GatewayError):
    status_code = 503
    code = "policy_unavailable"
