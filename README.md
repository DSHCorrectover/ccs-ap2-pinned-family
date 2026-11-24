# CCS receipt-corpus pinned family — AP2 crosswalk (google-agentic-commerce/AP2#402)

Receipt-layer semantics family for the AP2 receipt-verification crosswalk proposed in
[google-agentic-commerce/AP2#402](https://github.com/google-agentic-commerce/AP2/issues/402)
(2026-11-19, Correctover / IETF `draft-correctover-ccs` rev10).

Three vectors over a pinned bundle, one question each:

| Vector | Question | Expected outcome on the pin |
|---|---|---|
| `A1` budget-total recompute | Is the caller-claimed total consistent with the mandate amount (caller context untrusted, mandate only is authoritative)? | `violated` — claimed 27999 vs mandate 35999, with the departure named |
| `A2` unknown-outcome held | Is an unknown receipt status kept as a *named* `unresolved` state instead of being silently promoted? | `unresolved` — `status="Pending"` outside the `{Success, Error}` enum, `never_promoted: true` |
| `A3` verdict naming | Does a verdict dictionary stay usable by the next party (violated carries `departed`, unresolved carries `missing`)? | `violated` — two entries lack required naming, both named |

Gap printed as a gap (honest boundary): `payment_receipt` carries **no amount field** — that is an
issuance property of the AP2 receipt schema, not a defect of any implementation.

## Replay

```bash
python3 checker.py pinned-set-bundle.json   # exit 0 = all three vectors achieved
sha256sum -c manifest.sha256                # data lock
```

Latest replay receipt: [`receipts/replay-20261125.json`](receipts/replay-20261125.json)
(all three `achieved: true`, checker exit 0).

CI replays both commands on every push — a green run is the data lock.

## Provenance

- Author: Guigui Wang (wangguigui@correctover.com) · Correctover — IETF `draft-correctover-ccs` rev10 (datatracker), W3C Credentials CG participant.
- Schema constants (`vct`, receipt status enum) anchored against AP2 SDK schemas at commit `e1ea56d` of google-agentic-commerce/AP2 (fetched via GitHub API 2026-11-24, digests in `manifest.sha256`).
- Bundle pin: `manifest.sha256` covers `pinned-set-bundle.json`, `checker.py`, and the five `spec/*.json` schema files.

## License

- Code (`checker.py`, workflows): MIT — see `LICENSE`.
- Vector data (`pinned-set-bundle.json`, `spec/*.json`): [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) — reuse freely, no attribution required.
