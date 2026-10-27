import secrets
from django.db import models


def generate_centre_code():
    return "TM-C" + secrets.token_hex(4).upper()


def generate_assessment_reference():
    # Non-guessable alphanumeric assessment reference e.g. TM-A2026-F9B2C3
    return "TM-A" + secrets.token_hex(4).upper()
