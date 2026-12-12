"""Unique identifier generation helpers."""

import uuid


def generate_identifier(prefix, existing_ids, length=10):
    """Generate an uppercase prefixed ID that is not already in existing_ids."""
    known_ids = set(existing_ids)
    while True:
        candidate = "{}-{}".format(prefix, uuid.uuid4().hex[:length].upper())
        if candidate not in known_ids:
            return candidate


def generate_tracking_id(existing_ids):
    return generate_identifier("TRK", existing_ids)
