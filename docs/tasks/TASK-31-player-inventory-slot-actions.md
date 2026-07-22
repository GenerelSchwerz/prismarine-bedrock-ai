# TASK 31 - Player Inventory Slot Actions

- **Status:** `[x]` complete
- **Owner:** Codex / 2026-07-22
- **Scope:** Correct player inventory `item_stack_request` slot identities across the hotbar/main-inventory boundary and verify swap/equip behavior live.
- **Owned files:** `repos/prismarine-bedrock/src/builtins/inventory-actions.js`, `repos/prismarine-bedrock/src/builtins/inventory-simulation.js`, `repos/prismarine-bedrock/test/static/inventory-mirror.test.js`, `repos/prismarine-bedrock/test/live/inventory-actions.test.js`, `test/recorded-bds/scenarios/swap-hotbar-main-inventory.json`, `docs/tasks/TASK-31-player-inventory-slot-actions.md`
- **Related docs:** workspace/base/AI `AGENTS.md`, `repos/prismarine-bedrock/test/rules.md`, `test/recorded-bds/README.md`

## Goal

`bot.inventory.swap(0, 9)` and `bot.inventory.equip(9)` must send native Bedrock player-inventory slot identities and complete without an `item_stack_response` rejection on 1.26.10.

## Non-Goals

- Container-window transfer behavior.
- Armor/offhand actions.
- Changes to packet-parity tooling or raw artifact storage.

## Current Plan

- `[x]` Trace the slot mapping and identify the boundary defect.
- `[x]` Exploratory request/prediction changes and regression tests were reverted at user request pending human evidence.
- `[x]` Implement the correction and focused tests from the recorded native trace.
- `[x]` Run packet round-trip, static tests, focused Endstone e2e, and broader relevant checks; attempt Geyser and record its Java-runtime blocker.
- `[x]` Capture and compare a human slot 0 / slot 9 swap after both bot transports disconnected from BDS.

## Current State

- Worktree state: `prismarine-bedrock` has the implementation plus focused static/live tests. AI lab contains this task log and the human scenario as tracked-work candidates; raw logs remain ignored.
- Implemented: native player-inventory open/close lifecycle, negative odd request IDs, standalone request transport, raw logical main-inventory slots, hotbar container identity, and the recorded three-request cursor swap.
- Verified: focused pinned Endstone/BDS live swap and equip, base static, base fake-world, AI static, and packet round-trips.
- Infrastructure limitation: focused Geyser launch did not start because current Paper 26.2 requires Java 25+ and the installed runtime is Java 21.
- Known mismatch between notes and worktree: none.

## Change Ledger

| File | State | Notes |
| --- | --- | --- |
| `src/utils/inventory.js` | unchanged | Exploratory offset/inverse mapping was reverted and clean evidence proved it should remain unchanged. |
| `src/builtins/inventory-actions.js` | changed | Adds native negative IDs/cause, standalone sends, hotbar identity, raw main slot identity, and three-stage cursor swap. |
| `test/static/inventory-mirror.test.js` | changed | Asserts all three recorded requests and final response-driven inventory state. |
| `test/live/inventory-actions.test.js` | changed | Adds deterministic swap(0, 9) and equip(9, 0) Endstone/Geyser regressions. |
| `test/recorded-bds/scenarios/swap-hotbar-main-inventory.json` | changed | Human scenario with exact slot contents, packet-147 clearance, and held-stick completion check. |

## Parallel Subtasks

None.

## Evidence Log

- `2026-07-22` - source inspection - FAIL/INITIAL HYPOTHESIS, SUPERSEDED. Notes: correctly identified the missing hotbar container split, but the proposed main-inventory offset was disproved by the clean human trace; logical slot 9 remains protocol slot 9 for item-stack requests.
- `2026-07-22` - `git diff --check` in both submodules - PASS (line-ending conversion warnings only).
- `2026-07-22` - `pnpm --dir repos/prismarine-bedrock exec mocha test/static/inventory-mirror.test.js` - BLOCKED/HARNESS. Notes: PowerShell execution policy rejected `pnpm.ps1`; rerun with `pnpm.cmd`.
- `2026-07-22` - `pnpm.cmd install --frozen-lockfile` from workspace root - PASS. Notes: installed the fresh clone's missing dependencies without lockfile changes.
- `2026-07-22` - `pnpm.cmd --dir repos/prismarine-bedrock exec mocha test/static/inventory-mirror.test.js` - PASS, 4 passing.
- `2026-07-22` - `node scripts/roundtrip-packet.js scripts/tmp/item-stack-swap-boundary.json 1.26.10` - PASS. Notes: decoded source `hotbar` slot 0 stack 11 and destination `inventory` slot 0 stack 22 exactly.
- `2026-07-22` - base `pnpm.cmd run test:static` - PASS, 192 passing.
- `2026-07-22` - AI lab `pnpm.cmd run test:static` - PASS, 35 passing.
- `2026-07-22` - first focused Endstone launcher attempt - BLOCKED/HARNESS. Notes: `uv` was absent; installed `astral-sh.uv` 0.11.30 with winget. The failed attempt left an empty partial cache, preserved by moving it to `C:\Users\rocco\AppData\Local\Temp\pb-e2e\endstone-packages\endstone-f0abe050bd47.failed-20260722` before rebuilding.
- `2026-07-22` - focused Endstone run with unpinned `endstone` - INVALID/FAIL before spawn. Notes: current Endstone 0.11.6 installed BDS 1.26.33.1, which disconnected the 1.26.10 protocol client during login; no inventory request was sent. Raw run: `.e2e-servers/runs/2026-07-22T19-29-02-168Z`.
- `2026-07-22` - pinned Endstone 0.11.3 / BDS 1.26.12.2 focused run - INVALID/FAIL during setup. Notes: test used Java `/item replace` syntax on BDS, and its existing `assertSlot` calls passed `botState` instead of the inventory window expected by the shared helper. No boundary inventory action was sent. Raw run: `.e2e-servers/runs/2026-07-22T19-30-03-346Z`.
- `2026-07-22` - second pinned Endstone focused run - INVALID/FAIL during setup. Notes: Bedrock `/replaceitem` syntax was accepted, but the local helper hard-coded the Geyser `.` player prefix; Endstone reported `No targets matched selector`. No boundary inventory action was sent. Raw run: `.e2e-servers/runs/2026-07-22T19-31-13-364Z`.
- `2026-07-22` - third pinned Endstone focused run - FAIL/NEXT-LAYER. Notes: deterministic slots 0 and 9 were populated successfully. The corrected swap was embedded in `player_auth_input`; BDS disconnected without an `item_stack_response`. This agrees with existing native-client crafting evidence in TASK-08, where item stack requests are standalone packet 147, and with the unresolved embedded-request disconnect noted by TASK-27. Raw run: `.e2e-servers/runs/2026-07-22T19-31-50-176Z`.
- `2026-07-22` - fourth pinned Endstone focused run with standalone request - FAIL/NEXT-LAYER. Notes: BDS disconnected with code 21 immediately after the standalone swap request. User offered a human playthrough; scenario `swap-hotbar-main-inventory` added to capture the exact native packet. Raw run: `.e2e-servers/runs/2026-07-22T19-33-34-682Z`.
- `2026-07-22` - user requested evidence-first reset - PASS. Notes: all base-library production and test edits were reverted; `git status --short` in `prismarine-bedrock` is clean. Human scenario and task evidence retained.
- `2026-07-22` - `record-human --scenario=swap-hotbar-main-inventory` - PASS harness/completion but CONTAMINATED for parity. Server: Endstone 0.11.3 / BDS 1.26.12.2. Raw target: `logs/recorded-bds/swap-hotbar-main-inventory/human/2026-07-22T19-34-49-434Z/packets.jsonl`.
- `2026-07-22` - human `swap-hotbar-main-inventory` - PASS. Notes: step completed with nine received packet-147 requests, held item became `minecraft:stick`, and `scenario_end status=complete` was written. The Y=65 spawn caused a long fall toward the superflat ground near Y=-60; scenario now creates a platform at Y=-61 and spawns at Y=-60 for safe reruns. Raw/indexed trace: `logs/recorded-bds/swap-hotbar-main-inventory/human/2026-07-22T19-34-49-434Z/packets.jsonl` and `packets.sqlite`.
- `2026-07-22` - contaminated human trace query - PASS diagnosis. Notes: bounded step sequences 1466-1685 contain nine accepted packet-147 requests (`take`, `place`, and final `swap`) with matching packet-148 `ok` responses, but the fall/death had already moved sticks into hotbar slot 0 and diamonds elsewhere. Do not use this request sequence as the intended logical slot 0 / slot 9 parity reference; rerun on the safe platform.
- `2026-07-22` - safe-platform human rerun - PASS/PARITY SOURCE. Raw/index: `logs/recorded-bds/swap-hotbar-main-inventory/human/2026-07-22-safe-platform-rerun-2/packets.jsonl` and `packets.sqlite`. Trace map: seq 571 request `-37` standalone packet 147 `take` count 5 from `inventory` slot 9 stack 6 to `cursor` slot 0 stack 0; seq 572 response `ok`. Seq 609 request `-39` `swap` cursor stack 6 with `hotbar` slot 0 stack 5; seq 610 response `ok`. Seq 668 request `-41` `place` count 3 from cursor stack 5 to `inventory` slot 9 stack 0; seq 669 response `ok`. All requests use `custom_names=[]`, `cause=-1`. Seq 617 confirms held sticks in hotbar slot 0 after the swap stage.
- `2026-07-22` - focused `inventory-mirror.test.js` - PASS, 3 passing. Notes: regression emits `-1001 take`, `-1003 swap`, `-1005 place` and swaps local stacks only after accepted responses.
- `2026-07-22` - three 1.26.10 packet round-trips - PASS. Notes: cursor `take`, `swap`, and `place` preserve exact recorded container/slot fields, negative IDs, and cause `-1` through the installed serializer.
- `2026-07-22` - first post-trace pinned Endstone run - FAIL/DIAGNOSTIC. Notes: packet-147 shapes matched the three recorded actions, but requests made without an open player-inventory screen were rejected with status 49/50. Gophertunnel names these statuses `FailedToValidateSrcSlot` and `FailedToValidateDstSlot`. Raw run: `.e2e-servers/runs/2026-07-22T19-48-56-686Z`.
- `2026-07-22` - optional full-container-name experiment - FAIL/DIAGNOSTIC. Notes: omitting `dynamic_container_id` in the request objects did not change the rejection. Raw packet comparison showed the serializer's wire form otherwise matched the human request apart from request/stack IDs. Raw run: `.e2e-servers/runs/2026-07-22T19-52-16-426Z`.
- `2026-07-22` - indexed human precondition query - PASS/ROOT CAUSE. Notes: seq 513 is client `interact { action_id: open_inventory, target_entity_id: 1 }`; seq 514 is server `container_open { window_id: 2, window_type: inventory }`. The first accepted cursor request follows at seq 571. Player/cursor stack references are only valid after that inventory-screen handshake.
- `2026-07-22` - focused pinned Endstone 0.11.3 / BDS 1.26.12.2 live regression - PASS, 2 passing. Notes: `swap(0, 9)` and `equip(9, 0)` each opened the player inventory, completed accepted `take`/`swap`/`place` requests, closed the inventory, and produced the expected slots/held item. Raw run: `.e2e-servers/runs/2026-07-22T19-56-59-046Z`.
- `2026-07-22` - focused Geyser launch - BLOCKED/INFRASTRUCTURE before client start. Notes: the launcher downloaded Paper 26.2, which requires Java 25+, but the machine has Microsoft JDK 21. Raw run: `.e2e-servers/runs/2026-07-22T19-57-26-828Z`.
- `2026-07-22` - base `pnpm.cmd run test:static` - PASS, 191 passing plus 184 physics fixtures.
- `2026-07-22` - base `pnpm.cmd run test:fake-world` - PASS, 3 passing.
- `2026-07-22` - AI lab `pnpm.cmd run test:static` - PASS, 35 passing.
- `2026-07-22` - `git diff --check` in base - PASS (line-ending conversion warnings only).
- `2026-07-22` - current-main port - PASS. Notes: rebased the correction conceptually onto base `main` commit `7ffd26c` rather than merging the older `abb8044` implementation. The prediction/cursor model and public `inventory.actions.batch` API remain present; their player-slot projection now uses raw logical indices.
- `2026-07-22` - current-main focused static inventory mirror - PASS, 4 passing. Notes: covers the exact cursor swap sequence and `inventory.actions.batch(inventory => inventory.move(18, 0))`, including the inventory open/close lifecycle and response-driven prediction reconciliation.
- `2026-07-22` - current-main pinned Endstone 0.11.3 / BDS 1.26.12.2 live regression - PASS, 3 passing. Notes: `swap(0, 9)`, `equip(9, 0)`, and batched `move(18, 0)` all received `ok` item-stack responses and reached expected inventory state. Raw run: `.e2e-servers/runs/2026-07-22T20-12-14-877Z`.
- `2026-07-22` - current-main base `pnpm.cmd run test:static` - PASS, 199 passing plus 184 physics fixtures.
- `2026-07-22` - current-main base `pnpm.cmd run test:fake-world` - PASS, 3 passing.
- `2026-07-22` - current-main AI lab `pnpm.cmd run test:static` - PASS, 36 passing.

## Architecture Notes

- Clean human evidence proves logical main-inventory slot 9 stays `inventory` slot 9 in stack requests; it is not offset to protocol slot 0. Hotbar slot 0 uses container `hotbar` slot 0.
- An occupied/occupied swap is three sequential standalone requests through `cursor`: `take`, `swap`, `place`, each awaiting an `ok` response. A direct player-slot `swap` is not native parity.
- Native request IDs are negative odd values decreasing by two, and `cause` is `-1`. Repository history shows the prior prediction implementation also defaulted to `-1001` and decremented by two; the simplified current implementation regressed to positive increasing IDs.
- The player inventory must be opened with an `interact/open_inventory` handshake before requests that manipulate logical slots 9+, then closed if the API opened it. BDS status 49/50 was slot validation against the absent screen context, not a slot-offset error.

## Handoff

Implementation and verification are complete. A future Geyser rerun only needs a Java 25+ runtime for the current Paper artifact.

## Resume Notes

- Next step: none for the authoritative BDS behavior. Optionally rerun the two focused tests against Geyser after installing/selecting Java 25+.
- Do not repeat: slot-offset or optional-dynamic-container experiments; the missing player-inventory open handshake was the remaining cause.
- Raw logs: clean `logs/recorded-bds/swap-hotbar-main-inventory/human/2026-07-22-safe-platform-rerun-2/packets.jsonl`; contaminated first run under `2026-07-22T19-34-49-434Z`.

## Final Summary

`bot.inventory.swap(0, 9)` and `bot.inventory.equip(9)` now reproduce the native 1.26.10 player flow on the prediction-aware current base. The implementation opens the player inventory for main-slot actions, sends occupied swaps as three separately acknowledged requests through the cursor using native slot identities and negative odd IDs, reconciles each response with prediction state, then closes only the window it opened. `inventory.actions.batch` remains available and batched `move(18, 0)` now uses the same required inventory-screen context. The focused Endstone/BDS live tests pass.

## Failure Summary

The Geyser verification lane did not start because current Paper requires Java 25+ while the machine provides Java 21; no client request was executed in that lane.

## Completion Checklist

- `[x]` Task log updated with final evidence.
- `[x]` Current State and Change Ledger reflect the worktree.
- `[x]` Resume Notes say exactly what to do next, or Final Summary is filled.
- `[x]` Static tests or focused tests run.
- `[x]` Packet round-trip run for new packet shapes, if applicable.
- `[x]` Live test run or explicitly deferred with reason.
- `[x]` Raw debug logs kept out of git.
