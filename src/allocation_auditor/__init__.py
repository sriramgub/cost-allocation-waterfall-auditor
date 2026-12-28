"""Corporate shared-cost allocation waterfall auditor (Direct, Step-Down, Reciprocal)."""

from allocation_auditor.config import AllocationPolicy, load_policy
from allocation_auditor.engine import (
    allocate_direct,
    allocate_reciprocal,
    allocate_step_down,
    run_allocation_audit,
)
from allocation_auditor.fixture import generate_quarterly_snapshots

__all__ = [
    "AllocationPolicy",
    "allocate_direct",
    "allocate_reciprocal",
    "allocate_step_down",
    "generate_quarterly_snapshots",
    "load_policy",
    "run_allocation_audit",
]
__version__ = "1.0.0"
