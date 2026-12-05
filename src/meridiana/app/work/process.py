# SPDX-License-Identifier: GPL-3.0-or-later
"""Adapt the standalone job API to the shared process runner."""

from .job import resolve


def call(request, context):
    """Call an importable standalone function using its existing context keyword."""
    module, function, arguments = request
    context.cancel_on_publish = True
    context.checkpoint()
    target = resolve(f"{module}:{function}", standalone=True)
    result = target(*arguments, context=context)
    context.checkpoint()
    return result
