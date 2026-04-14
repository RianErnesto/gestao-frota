from rest_framework.exceptions import AuthenticationFailed, ValidationError


class InvalidCredentialsError(AuthenticationFailed):
    default_detail = "Credenciais invalidas."
    default_code = "invalid_credentials"


class DuplicateEmailError(ValidationError):
    default_detail = {"email": ["Ja existe um usuario com este email."]}
    default_code = "duplicate_email"
