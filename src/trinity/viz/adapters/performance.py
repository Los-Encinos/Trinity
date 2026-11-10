"""Performance publication requires an audited, accepted measurement schema.

The local candidates named in the plan are rejected runs. This module deliberately
does not infer samples or recreate timings from published medians.
"""


def load_measurements(*args, **kwargs):
    raise ValueError("Performance adapter deferred: supply an accepted audited measurement schema")
