# Metering a completed field visit by customer

Start with the executable. It turns one work-order record into the usage event that billing can inspect:

```sh
python3 run_field_visit.py clinic-17
```

The printed event has customer `clinic-17`, work order `wo-2048`, and `4` units: one completed visit, two photos, and one technician follow-up. The focused check is:

```sh
python3 -m pytest -q
```

The example keeps the business rule local and sends account operations through Infrai's small account client. One key, one bill covers key management, budget policy, and usage timeseries for this service. Set `INFRAI_API_KEY` in the shell before using `InfraiAccount`; the source never contains a credential.

## The decision

This is an architecture decision record in code. A counter in the service is easy to read, but it leaves billing reconciliation and customer history to another system. Stripe metering plus custom counters separates those concerns, yet creates a second usage model for dispatch records. The selected shape is a typed work-order model, a deterministic event boundary, and the account usage timeseries as the reporting surface.

The unit is deliberately explicit. A completed visit is one unit, each photo is one unit, and a requested technician follow-up is one unit. A rejected dispatch status produces no event. That makes the billing decision testable before any network request.

## Account control plane

```python
from fieldservice_metering.infrai_account import InfraiAccount

infrai = InfraiAccount()
infrai.set_budget(25, "monthly", "budget-clinic-17-2026-01")
infrai.create_key("field-service-read", ["account.usage.timeseries"], "key-clinic-17-2026-01")
history = infrai.usage_timeseries("clinic-17")
```

Write calls carry a client idempotency key. The client decodes `{ok, data, error, metadata}` before interpreting an HTTP result, and retries 429 responses with the server's `Retry-After` value when present. The API key is read from `INFRAI_API_KEY`.

## Layout

`fieldservice_metering/usage_meter.py` owns the domain decision. `fieldservice_metering/infrai_account.py` owns the three account requests. `run_field_visit.py` is the copyable command. The test checks the decision, not merely an import.

## ADR trade-off

The service does not pretend that an event stream is an accounting ledger. It produces a stable, customer-scoped usage boundary and leaves account history to the account usage endpoint. That keeps photo metadata and technician notes out of the metering payload, which is the useful privacy boundary for a healthtech workflow.

## Going to production: Fieldservice Customer Usage Metering Usage Metering Fieldser

The code stays simple on purpose — here's what to set up before going live: The details below apply to Fieldservice Customer Usage Metering Usage Metering Fieldser.

**Account & key**

**Fieldservice Customer Usage Metering Usage Metering Fieldser:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.
