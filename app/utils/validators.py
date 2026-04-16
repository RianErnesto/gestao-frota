import re

from django.conf import settings
from django.core.exceptions import ValidationError

CPF_LENGTH = 11
CPF_FIRST_CHECK_DIGIT_INDEX = 9
CPF_SECOND_CHECK_DIGIT_INDEX = 10
DIVISOR_MODULE = 11
MULTIPLIER_MODULE = 10

BYTES_PER_MB = 1024 * 1024

OLD_PLATE_PATTERN = re.compile(r"^[A-Z]{3}-\d{4}$")
MERCOSUL_PLATE_PATTERN = re.compile(r"^[A-Z]{3}\d[A-Z]\d{2}$")

ALLOWED_PHOTO_CONTENT_TYPES = ["image/jpeg", "image/png"]


def validate_cpf(value):
    cpf_digits = re.sub(r"\D", "", value)

    if len(cpf_digits) != CPF_LENGTH:
        raise ValidationError("CPF deve conter 11 digitos.")

    if cpf_digits == cpf_digits[0] * CPF_LENGTH:
        raise ValidationError("CPF invalido.")

    for i in range(CPF_FIRST_CHECK_DIGIT_INDEX, CPF_SECOND_CHECK_DIGIT_INDEX + 1):
        total = sum(int(cpf_digits[num]) * ((i + 1) - num) for num in range(0, i))
        check_digit = ((total * MULTIPLIER_MODULE) % DIVISOR_MODULE) % MULTIPLIER_MODULE
        if check_digit != int(cpf_digits[i]):
            raise ValidationError("CPF invalido.")


def validate_brazilian_plate(value):
    if not OLD_PLATE_PATTERN.match(value) and not MERCOSUL_PLATE_PATTERN.match(value):
        raise ValidationError(
            "Placa deve seguir o formato ABC-1234 ou ABC1D23 (Mercosul)."
        )


def validate_photo_size(file):
    max_size_bytes = settings.MAX_PHOTO_SIZE_MB * BYTES_PER_MB
    if file.size > max_size_bytes:
        raise ValidationError(
            f"Foto excede o tamanho maximo de {settings.MAX_PHOTO_SIZE_MB}MB."
        )


def validate_photo_format(file):
    if file.content_type not in ALLOWED_PHOTO_CONTENT_TYPES:
        raise ValidationError("Formato de foto invalido. Use JPEG ou PNG.")
