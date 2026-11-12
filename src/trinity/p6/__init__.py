"""P6: classical, paired integration benchmark for the implemented QCD core."""

PROTOCOL_VERSION = "0.2.1"
GENERATOR_VERSION = "p6-1"
ARMS = ("T-FULL", "C-MOD", "T-noQ", "T-noG", "T-noH")
FAMILIES = tuple(f"F{i}" for i in range(6))
LAYOUTS = ("compact", "dispersed", "adversarial")
