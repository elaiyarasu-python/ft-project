class UserDomainError(Exception):
    message = "User operation failed"


class EmailAlreadyRegisteredError(UserDomainError):
    message = "Email already registered"


class UserNotFoundError(UserDomainError):
    message = "User not found"


class InvalidCredentialsError(UserDomainError):
    message = "Invalid email or password"


class InactiveUserError(UserDomainError):
    message = "User account is inactive"

