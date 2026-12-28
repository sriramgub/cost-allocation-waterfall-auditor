"""Domain exceptions raised at allocation input, Essbase rule, and solver boundaries."""


class AllocationAuditorError(Exception):
    """Base error for all cost allocation waterfall auditor failures."""


class SnapshotValidationError(AllocationAuditorError):
    """Raised when BU P&L or shared-pool inputs violate positivity or completeness."""


class PolicyConfigError(AllocationAuditorError):
    """Raised when policy.json is missing required keys or has invalid thresholds."""


class EssbaseContractError(AllocationAuditorError):
    """Raised when essbase/allocation_rules.csc cannot be parsed or is mathematically invalid."""


class SingularAllocationMatrixError(AllocationAuditorError):
    """Raised when reciprocal inter-pool coefficients form a singular matrix."""
