# IAM automation

[AI-assisted ticket triage](ticket-triage/) · Run a local Python model on synthetic IAM tickets and see when it requests human review.

## Offline account review

Which identities should an access reviewer examine first? This Python utility reads an export of active accounts and prints JSON findings. It makes no network requests or account changes.

## Run the example

Use Python 3.10 or later from the repository root. No external packages are required.

```sh
python review.py sample.csv --as-of 2026-06-30
python -m unittest -v
```

| Synthetic account | Expected result | Reviewer action |
| --- | --- | --- |
| staff-01 | Omitted | No rule matched |
| admin-02 | Privileged and inactive for 90 days | Confirm continued need with the owner |
| svc-03 | Missing owner and unknown activity | Find a sponsor and check workload telemetry |
| svc-04 | Privileged, recently active | Review the scope of granted rights |

## Change one assumption

Run the same example with `--days 91`. The stale flag disappears for admin-02. Its privileged review remains. The threshold is inclusive and the default of 90 days is an example policy.

## Input contract

Use the exact header in [sample.csv](sample.csv). Supply a unique case-sensitive account ID, kind (`human` or `service`), privilege flag (`yes` or `no`), owner and last use date in YYYY-MM-DD format. Blank owner and activity fields create separate findings. Invalid dates, future activity or duplicate IDs stop the run.

## Limits

An export may omit group-derived privileges or workload activity. Resolve effective privileges upstream and use workload-specific activity records for service accounts. An unknown date does not establish inactivity. Investigate findings before changing access.

Only synthetic records belong in this public repository. Keep operational exports and generated reports in approved private storage.
