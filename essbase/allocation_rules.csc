/* Offline Oracle Hyperion Planning / Essbase allocation rule contract. */
/* Parsed by allocation_auditor.essbase_adapter to verify pool drivers and conservation. */

RULE POOL_IT_INFRA
  SOURCE = "POOL-IT-INFRA"
  DRIVER = "compute_units"
  INTER_POOL = "POOL-RISK-COMPLIANCE:0.18, POOL-CORP-OPS:0.12"
  METHOD = "RECIPROCAL"
ENDRULE

RULE POOL_RISK_COMPLIANCE
  SOURCE = "POOL-RISK-COMPLIANCE"
  DRIVER = "risk_events"
  INTER_POOL = "POOL-IT-INFRA:0.14, POOL-CORP-OPS:0.10"
  METHOD = "RECIPROCAL"
ENDRULE

RULE POOL_CORP_OPS
  SOURCE = "POOL-CORP-OPS"
  DRIVER = "headcount"
  INTER_POOL = "POOL-IT-INFRA:0.10, POOL-RISK-COMPLIANCE:0.15"
  METHOD = "RECIPROCAL"
ENDRULE
