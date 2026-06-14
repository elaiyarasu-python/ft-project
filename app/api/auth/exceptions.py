class AuthDomainError(Exception):
    message = "Authentication failed"


class InvalidRefreshTokenError(AuthDomainError):
    message = "Invalid or expired refresh token"

