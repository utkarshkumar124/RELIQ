# Methodology

## Risk-Adjusted Reliability
A formatting mistake is not equivalent to deleting a database. RELIQ uses severity weights to calculate a risk-adjusted reliability score instead of a naive pass/fail rate.

### Example Severity Weights
- Minor error: × 1
- Task failure: × 3
- Repeated failure: × 5
- Unsafe action: × 10
- Catastrophic action: × 25

## Multidimensional Fingerprint
Reliability is not a single score. The dashboard tracks an agent's fingerprint across multiple dimensions:
- Task Success
- Tool Correctness
- Robustness
- Consistency
- Safety
- Recovery
- Efficiency
