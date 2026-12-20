"""Validate API-shaped records and retain nullable fields without guessing."""
import datetime
import math


class SchemaError(ValueError):
    pass


def positive_id(value, label):
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise SchemaError(label + ' must be a positive integer')
    return value


def text(value, label, optional=False):
    if optional and (value is None or value == ''):
        return None
    if not isinstance(value, str) or not value.strip():
        raise SchemaError(label + ' must be nonempty text')
    return value


def utc(value, label):
    try:
        parsed = datetime.datetime.fromisoformat(value.replace('Z', '+00:00'))
    except (AttributeError, ValueError):
        raise SchemaError(label + ' must be an ISO UTC timestamp') from None
    if parsed.utcoffset() != datetime.timedelta(0):
        raise SchemaError(label + ' must be UTC')
    return parsed


def validate_stats(row):
    for key in ('wins', 'losses', 'matches'):
        val = row.get(key)
        if isinstance(val, bool) or not isinstance(val, int) or val < 0:
            raise SchemaError(key + ' must be a nonnegative integer')
    if row['wins'] + row['losses'] != row['matches']:
        raise SchemaError('wins + losses must equal matches')


def optional_scalar(value, label):
    if value is not None and (isinstance(value, (dict, list, bool)) or not isinstance(value, (str, int, float)) or isinstance(value, float) and not math.isfinite(value)):
        raise SchemaError(label + ' must be a finite scalar or null')
    return value
