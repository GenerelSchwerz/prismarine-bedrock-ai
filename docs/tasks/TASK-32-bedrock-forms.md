# TASK 32 - Bedrock Forms

- **Status:** `[x]` complete
- **Owner:** Codex / 2026-07-22
- **Scope:** Add complete Bedrock modal-form packet handling to the base runtime and capture-driven Endstone/BDS scenarios for every standard form family and lifecycle path.
- **Owned files:** `repos/prismarine-bedrock/src/builtins/forms.js`, form-specific base tests/docs, `scripts/endstone-packet-recorder/src/endstone_packet_recorder/recorder.py`, form-specific recorder tests, `test/recorded-bds/scenarios/bedrock-forms.json`, `test/recorded-bds/bots/bedrock-forms.js`, and this log.
- **Related docs:** workspace `AGENTS.md`, this repo's `AGENTS.md`, `test/recorded-bds/README.md`, installed `minecraft-data` 1.26.10 schema, `ref/bedrock-protocol-docs`, `ref/gophertunnel`, and `ref/geyser`.

## Goal

Expose parsed, lifecycle-aware Bedrock forms through a built-in bot API. Success covers action/simple, message/modal, and custom forms; every standard custom component; button lookup; waiting; version-aware submit/close/busy responses; server settings; server-forced close; malformed and forward-compatible payloads; and runnable BDS capture scenarios that can be paired with bot live tests.

## Non-Goals

- Do not add a Codex plugin or move packet evidence into the base library.
- Do not implement the separate data-driven UI/dialog packet family as though it were `modal_form_request`.
- Do not edit unrelated inventory-action work.

## Current Plan

- `[x]` Verify clean main branches and inspect local packet/reference sources.
- `[x]` Implement the forms built-in and focused static coverage.
- `[x]` Add library API documentation and bot live-test coverage.
- `[x]` Extend the Endstone recorder scenario driver with form specifications.
- `[x]` Add action/message, custom-control, and lifecycle BDS scenarios plus a bot recreation.
- `[x]` Run packet round-trips, base tests, AI tests, and the BDS bot capture.

## Current State

- Worktree state: workspace and both submodules were clean on `main` before this task log was added.
- Implemented: base `forms` built-in plus 19 focused tests covering classic and current Endstone payloads, strongly separated form/id/raw-packet APIs, response versions, settings, malformed payloads, and close lifecycle.
- Implemented: declarative Endstone action/message/custom form serving, all current controls, delays, callbacks, and server-forced close support in the scenario recorder.
- Live-proven: the seven-step `bedrock-forms` bot scenario completed against Endstone 0.11.3 / BDS 1.26.12.2 and produced an indexed capture.
- Optional follow-up: capture the same scenario with a human client if a human-vs-bot comparison is desired; it is not required for the requested bot live test.
- Known mismatch between notes and worktree: none.

## Change Ledger

| File | State | Notes |
| --- | --- | --- |
| `docs/tasks/TASK-32-bedrock-forms.md` | changed | Durable scope, protocol notes, evidence, and handoff. |
| `../prismarine-bedrock/src/builtins/forms.js` | changed | Auto-loaded form parser, lifecycle state, wait/select/respond/close helpers, settings handling, and close-stack handling. |
| `../prismarine-bedrock/test/static/forms.test.js` | changed | Nineteen focused tests across supported form types, classic/current Endstone shapes, explicit reference APIs, and response paths. |
| `../prismarine-bedrock/docs/reference/forms.md` | changed | Form API, lifecycle, raw parser, and explicit `*ById` variants. |
| `../prismarine-bedrock/docs/README.md`, `../prismarine-bedrock/docs/API.md` | changed | Forms reference links and built-in API index entry. |
| `scripts/endstone-packet-recorder/src/endstone_packet_recorder/recorder.py` | changed | Declarative action/message/custom form builders, scheduling, callbacks, and forced close. |
| `test/static/fixtures/endstone-forms-smoke.py`, `test/static/endstone-packet-recorder.test.js` | changed | Fake-Endstone coverage for every supported form control and scheduling path. |
| `test/recorded-bds/scenarios/bedrock-forms.json` | changed | Seven-step form request/response/cancel/forced-close scenario. |
| `test/recorded-bds/bots/bedrock-forms.js` | changed | Live bot assertions and responses using form objects plus `respondById`. |
| `test/recorded-bds/README.md` | changed | Declarative scenario form schema and lifecycle markers. |
| `ref/minecraft-data`, `ref/bedrock-protocol-docs`, `ref/gophertunnel`, `ref/geyser` | inspected | External sources only; no edits. |

## Parallel Subtasks

None. No sub-agents were requested.

## Evidence Log

- `2026-07-22` - `git status --short` in workspace and both submodules - PASS. Notes: all three were clean and on `main`.
- `2026-07-22` - `pnpm.cmd run ref:status` - PASS. Notes: local reference heads recorded; Geyser and Gophertunnel were current as of 2026-07-22.
- `2026-07-22` - local serializer smoke for modern `modal_form_response` submit and cancel shapes - PASS. Notes: 1.26.10 accepts response flags plus `cancel_reason: closed`.
- `2026-07-22` - `pnpm.cmd exec mocha test/static/forms.test.js` in base repo - PASS. Notes: 19 passing after explicit reference APIs and live-derived Endstone `rawtext`/`elements`/`submit` handling.
- `2026-07-22` - `pnpm.cmd run test:static` in AI repo - PASS. Notes: 37 passing, including the new fake-Endstone form matrix.
- `2026-07-22` - first `bedrock-forms` bot run - HARNESS BLOCKED. Notes: `uv` was not visible to the inherited shell; rerun used the installed Winget package directory for the process only.
- `2026-07-22` - second `bedrock-forms` bot run - EVIDENCE/FAIL. Notes: packet 100 exposed current Endstone rich-text `elements`; after parsing that shape, the run exposed custom submit label field `submit`. Both were added as regressions.
- `2026-07-22` - third `bedrock-forms` bot run against Endstone 0.11.3 / BDS 1.26.12.2 - PASS. Notes: client exit 0, seven completed steps, `scenario_end status=complete`, 888 packets indexed.
- `2026-07-22` - targeted live DB query - PASS. Notes: seven packet-100 requests; response data `0`, `true`, `false`, and `[null,null,null,0,"Bot",false,7.5,1]`; explicit `closed` and `busy` cancellations; packet 310 forced close with no response packet for that form.

## Architecture Notes

- Packet IDs are stable in the installed schema: request `0x64`, response `0x65`, server-settings request `0x66`, and server-settings response `0x67`.
- Since 1.19.20 the response has independent optional response-data and cancel-reason flags. Cancel reasons are `closed` and `busy`. Older schemas use a JSON string field and represent close as `null`.
- Wire form types are `form` (action/simple), `modal` (two-button message), and `custom_form` (ordered controls).
- Classic custom controls are dropdown, input, label, slider, step slider, and toggle. Current Endstone/BDS also exposes header and divider presentation controls in action and custom forms. The live accepted custom response confirmed `null` slots for header, label, and divider.
- Current Endstone action payloads use rich-text `title`/`content` plus an `elements` array; custom payloads use rich text plus `content` and a `submit` field. These normalize to the same API as classic payloads.
- Simple/action buttons may contain path or URL images. Custom forms may contain a top-level icon and a custom submit-button label.
- The 1.26.10 schema includes `clientbound_close_form`, which clears the entire client form stack without closing inventories.
- Geyser stores forms by ID, consumes a response once, handles server settings as a custom form, and can force-close the form stack.
- The user-provided paste establishes expected helpers: wait, enumerate buttons, click by text/id, submit, and close. Its modern close packet omits an explicit cancel reason, so it is evidence for ergonomics rather than the final serializer shape.

## Handoff

The base implementation, explicit reference APIs, recorder form driver, scenario, bot runner, static suites, and live BDS bot run are green.

## Resume Notes

- Optional next step: run `pnpm recorded-bds:gym record-human --scenario=bedrock-forms`, then compare the human and bot traces.
- Do not repeat: packet schema, Geyser `FormCache`, Gophertunnel cancel semantics, or Endstone 0.11.3 form API discovery.
- Raw live artifacts: `logs/recorded-bds/bedrock-forms/bot/2026-07-22T20-45-01-348Z/` (ignored).

## Final Summary

Added complete native Bedrock form handling plus a declarative Endstone form scenario system. The bot live test passed all action, message, custom-control, close, busy, and server-forced-close steps against BDS.

## Failure Summary

Two pre-success attempts were retained only under ignored logs: one launcher environment failure (`uv` absent from inherited `PATH`) and one live-derived parser mismatch that was fixed and regression-tested.

## Completion Checklist

- `[x]` Task log updated with final evidence.
- `[x]` Current State and Change Ledger reflect the worktree.
- `[x]` Resume Notes say exactly what to do next, or Final Summary is filled.
- `[x]` Static tests or focused tests run.
- `[x]` Packet round-trip run for new packet shapes, if applicable.
- `[x]` Live test run or explicitly deferred with reason.
- `[x]` Raw debug logs kept out of git.
