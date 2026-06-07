import os
from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError

phone_validator = RegexValidator(
    regex=r'^\d{10}$',
    message='numero composé de 10 chiffres'
)

def validate_max_5mb(value):
    limit = 5 * 1024 * 1024
    if value.size > limit:
        raise ValidationError('L\'image ou le document ne doit pas dépasser 5 Mo.')

def validate_max_50mb(value):
    limit = 50 * 1024 * 1024
    if value.size > limit:
        raise ValidationError('La vidéo est trop lourde (Max 50 Mo). Compressez-la avant l\'envoi !')