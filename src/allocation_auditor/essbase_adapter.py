"""Offline Oracle Hyperion Planning / Essbase allocation rule contract parser."""

from __future__ import annotations

import re
from pathlib import Path

from allocation_auditor.errors import EssbaseContractError
from allocation_auditor.models import EssbaseRule

DEFAULT_CSC_PATH = Path(__file__).resolve().parents[2] / "essbase" / "allocation_rules.csc"
RULE_BLOCK_RE = re.compile(r"RULE\s+(?P<name>\w+)(?P<body>.*?)ENDRULE", re.DOTALL)
KV_RE = re.compile(r'(?P<key>\w+)\s*=\s*"(?P<val>[^"]+)"')


def parse_essbase_rules(path: Path | str | None = None) -> dict[str, EssbaseRule]:
    """Parse RULE ... ENDRULE blocks from an offline Essbase .csc contract file."""
    target = Path(path) if path is not None else DEFAULT_CSC_PATH
    if not target.exists():
        raise EssbaseContractError(f"Essbase rule contract not found: {target}")
    text = target.read_text(encoding="utf-8")
    rules: dict[str, EssbaseRule] = {}

    for match in RULE_BLOCK_RE.finditer(text):
        rule_name = match.group("name").strip()
        kv = {
            m.group("key").strip(): m.group("val").strip()
            for m in KV_RE.finditer(match.group("body"))
        }
        for req in ("SOURCE", "DRIVER", "INTER_POOL", "METHOD"):
            if req not in kv:
                raise EssbaseContractError(f"Rule {rule_name} missing required key {req}")

        shares: dict[str, float] = {}
        for part in kv["INTER_POOL"].split(","):
            item = part.strip()
            if not item:
                continue
            if ":" not in item:
                raise EssbaseContractError(f"Malformed INTER_POOL entry '{item}' in {rule_name}")
            pool_id, val_s = item.split(":", 1)
            weight = float(val_s.strip())
            if weight < 0 or weight >= 1.0:
                raise EssbaseContractError(f"Invalid inter-pool weight {weight} in {rule_name}")
            shares[pool_id.strip()] = weight

        if sum(shares.values()) >= 1.0:
            raise EssbaseContractError(f"Inter-pool shares sum >= 1.0 in {rule_name}")

        rule = EssbaseRule(
            rule_name=rule_name,
            source_pool=kv["SOURCE"],
            driver_key=kv["DRIVER"],
            inter_pool_shares=shares,
            method=kv["METHOD"],
        )
        rules[rule.source_pool] = rule

    if not rules:
        raise EssbaseContractError("No allocation rules parsed from Essbase contract")
    return rules
