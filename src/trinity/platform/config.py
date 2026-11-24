"""Strict configuration resolution and domain capability checks before workers start."""

import copy
import itertools
import math

PROTOCOL = "trinity-unification-exploratory-v0.1"
DOMAINS = ("arithmetic", "sid", "poisson", "qcd", "symbolic", "physical", "r1")


def _merge(defaults, supplied, path="config"):
    if not isinstance(supplied, dict):
        raise ValueError(f"{path} must be an object")
    unknown = set(supplied) - set(defaults)
    if unknown:
        raise ValueError(f"unknown {path} options: {sorted(unknown)}")
    result = copy.deepcopy(defaults)
    for key, value in supplied.items():
        result[key] = (
            _merge(defaults[key], value, f"{path}.{key}")
            if isinstance(defaults[key], dict)
            else copy.deepcopy(value)
        )
    return result


def resolve(value):
    defaults = {
        "schema_version": 1,
        "protocol_version": PROTOCOL,
        "domain": "symbolic",
        "profile": "baseline",
        "master_seed": 20261112,
        "worlds": 1,
        "repetitions": 1,
        "warmups": 1,
        "factorial": False,
        "dependencies": "full",
        "policy": "sid",
        "qcd": "off",
        "geometry": "spherical",
        "coordination": "regional",
        "growth": "none",
        "resources": {
            "budget_s": 3600.0,
            "job_timeout_s": 120.0,
            "memory_bytes": 2 * 1024**3,
            "capacity": 1,
            "audit_reserve_s": 60.0,
            "numerical_threads": 1,
        },
        "case": {
            "family": "F3",
            "layout": "compact",
            "scale": 16,
            "n": 7,
            "method": "direct",
            "policy": "fixed",
        },
        "model": {
            "kind": "heuristic",
            "parameters": [],
            "executor": "coherent",
            "checkpoint": None,
        },
    }
    config = _merge(defaults, value)
    if (
        type(config["schema_version"]) is not int
        or config["schema_version"] != 1
        or config["protocol_version"] != PROTOCOL
    ):
        raise ValueError("unsupported unification schema/protocol")
    choices = {
        "domain": DOMAINS,
        "profile": ("baseline", "smoke", "exploratory"),
        "dependencies": ("full", "sid"),
        "policy": ("sid", "fifo", "adaptive", "crc", "graph"),
        "qcd": ("off", "predictor", "episode"),
        "geometry": ("spherical", "compiled"),
        "coordination": ("regional", "flat"),
        "growth": ("none", "r1", "regional"),
    }
    for key, allowed in choices.items():
        if config[key] not in allowed:
            raise ValueError(f"unsupported {key}: {config[key]}")
    for key in ("worlds", "repetitions"):
        if type(config[key]) is not int or config[key] < 1:
            raise ValueError(f"positive integer {key} required")
    if (
        type(config["master_seed"]) is not int
        or type(config["warmups"]) is not int
        or config["warmups"] != 1
    ):
        raise ValueError("integer seed and one separate warmup required")
    if type(config["factorial"]) is not bool:
        raise ValueError("factorial must be boolean")
    resource = config["resources"]
    for key, number in resource.items():
        if type(number) not in (int, float) or not math.isfinite(number) or number <= 0:
            raise ValueError(f"positive finite resource required: {key}")
    for key in ("memory_bytes", "capacity", "numerical_threads"):
        if type(resource[key]) is not int:
            raise ValueError(f"integer resource required: {key}")
    if resource["numerical_threads"] != 1 or resource["capacity"] != 1:
        raise ValueError("v0.1 matched profiles require capacity=1 and one numerical thread")
    if resource["budget_s"] > 86400 or resource["memory_bytes"] > 16 * 1024**3:
        raise ValueError("campaign exceeds 24 hours/16 GiB")
    if (
        resource["audit_reserve_s"] >= resource["budget_s"]
        or resource["job_timeout_s"] > resource["budget_s"] - resource["audit_reserve_s"]
    ):
        raise ValueError("job limit conflicts with global budget/audit reserve")
    domain = config["domain"]
    if domain not in ("sid", "symbolic") and (
        config["dependencies"] != "full" or config["policy"] != "sid"
    ):
        raise ValueError("scheduling components require the SID or symbolic DAG adapter")
    if config["qcd"] == "predictor" and domain != "symbolic":
        raise ValueError("QCD predictor requires the P6 feature encoder")
    if (domain == "qcd") != (config["qcd"] == "episode"):
        raise ValueError("QCD domain requires explicit episode mode")
    if config["geometry"] == "compiled" and domain not in ("sid", "symbolic"):
        raise ValueError("compiled topology is supported by SID and symbolic adapters")
    if config["factorial"] and domain != "symbolic":
        raise ValueError("factorial matrix requires symbolic domain")
    if config["growth"] != "none" and not (
        (domain == "r1" and config["growth"] == "r1")
        or (domain == "sid" and config["growth"] == "regional")
        or (
            domain == "poisson"
            and config["growth"] == "regional"
            and config["case"]["method"] == "multilevel"
        )
    ):
        raise ValueError("unsupported growth capability")
    case = config["case"]
    if (
        case["family"] not in tuple(f"F{i}" for i in range(6))
        or case["layout"] not in ("compact", "dispersed", "adversarial")
        or case["scale"] not in (16, 64, 256)
    ):
        raise ValueError("unsupported P6 case")
    if (
        type(case["n"]) is not int
        or case["n"] not in (7, 15, 31, 63)
        or case["method"] not in ("direct", "multilevel")
        or case["policy"] not in ("fixed", "full", "selective")
    ):
        raise ValueError("unsupported regional numerical case")
    if case["policy"] != "fixed" and (
        case["method"] != "multilevel" or config["growth"] != "regional"
    ):
        raise ValueError("full/selective capacity needs explicit regional multilevel growth")
    model = config["model"]
    if config["factorial"] and model["kind"] == "mlp":
        raise ValueError(
            "factorial v0.1 requires heuristic/fixed control; MLP needs a separate checkpoint"
        )
    if model["kind"] not in ("heuristic", "fixed", "mlp", "qcd") or model["executor"] not in (
        "coherent",
        "scalar",
    ):
        raise ValueError("unsupported scoring model/executor")
    if not isinstance(model["parameters"], list) or any(
        type(x) not in (int, float) or not math.isfinite(x) for x in model["parameters"]
    ):
        raise ValueError("finite model parameter list required")
    if model["checkpoint"] is not None and (
        not isinstance(model["checkpoint"], dict) or set(model["checkpoint"]) != {"path", "sha256"}
    ):
        raise ValueError("checkpoint requires path and sha256")
    # Model shape is checked here even for a factorial control configuration.
    if config["qcd"] == "predictor" or config["factorial"]:
        if model["checkpoint"] is None and len(model["parameters"]) != 12:
            raise ValueError("QCD predictor requires 12 frozen parameters or a hashed checkpoint")
    elif model["kind"] == "mlp" and model["checkpoint"] is None and len(model["parameters"]) != 13:
        raise ValueError("MLP requires 13 frozen parameters")
    return config


def variants(config):
    config = resolve(config)
    if not config["factorial"]:
        return [config]
    result = []
    for sid, crc, qcd, geometry in itertools.product((False, True), repeat=4):
        item = copy.deepcopy(config)
        item.update(
            factorial=False,
            dependencies="sid" if sid else "full",
            policy="crc" if crc else "sid",
            qcd="predictor" if qcd else "off",
            geometry="compiled" if geometry else "spherical",
        )
        result.append(resolve(item))
    return result


def describe(config):
    from trinity.qcd.audit import digest

    config = resolve(config)
    return {
        "protocol_version": PROTOCOL,
        "config": config,
        "config_hash": digest(config),
        "variants": len(variants(config)),
        "jobs": len(variants(config))
        * config["worlds"]
        * (config["repetitions"] + config["warmups"]),
        "routes": "sid-regional-strict-v1" if config["domain"] == "sid" else "domain-native",
        "confirmation": False,
        "growth": config["growth"],
    }
