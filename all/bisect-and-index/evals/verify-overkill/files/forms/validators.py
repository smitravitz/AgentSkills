import re

EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ValidationError(Exception):
    pass


def validate_email(value):
    if not EMAIL.match(value):
        raise ValidationError("Invlaid email address")
    return value


def validate_age(value):
    if not 0 < value < 150:
        raise ValidationError("Age must be between 1 and 149")
    return value
