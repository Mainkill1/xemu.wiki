# PGR2 Performance Test Routes

This page records the canonical automated Project Gotham Racing 2 workloads used by the xemu performance lab. Keep these routes stable so results from different commits and hosts remain comparable.

## Workload identities

| Workload | Start state | Purpose |
| --- | --- | --- |
| PGR2 full start | Fresh HDD seed and a new xemu process | Startup plus deterministic menu-to-race progression, followed by live gameplay |
| PGR2 snapshot | Named retained guest snapshot | Repeatable scene testing without startup or menu traversal |

Do not combine these rows or compare their raw frame metrics as if they were the same workload. A full-start result must not be labeled a snapshot result, and a snapshot result does not validate fresh-start behavior.

## Canonical full-start input route

The Windows lab route starts with a 10-second emulator/firmware settle, then waits the suffix delay before sending each key:

```text
A-3, A-10, A-2, A-2, F-2, A-2, A-2, A-2, A-2, A-2, A-7
```

`A` is the Xbox A button. `F` is the lab keyboard binding for left-stick right. Expressed as absolute press times after launch, the sequence is:

| Elapsed | Input |
| ---: | --- |
| 13 s | A |
| 23 s | A |
| 25 s | A |
| 27 s | A |
| 29 s | Left stick right |
| 31 s | A |
| 33 s | A |
| 35 s | A |
| 37 s | A |
| 39 s | A |
| 46 s | A |

Wait another 10 seconds before the race-entry capture. The first early A press skips the startup videos when the guest controller is attached. The later inputs select the player profile, Single Player, Arcade Racing, Street Racing, the event, difficulty and race start.

The canonical Windows source is `run-pgr2-freshboot-presentmon.ps1`, SHA-256 `cff35d8a9086945f9c6d07865a0cca7065229ca7db84bf6a165a240c7d86a418` as validated on 2026-09-22.

## Required controller binding

Setting only `port1_connected = 1` creates the virtual port but does not attach the keyboard input provider. Automated key injection requires an explicit binding:

```toml
[input.bindings]
port1_driver = 'usb-xbox-gamepad'
port1 = 'keyboard'

[input.virtual_ports]
port1_connected = 1
```

Without `[input.bindings]`, the title screen can time out into attract mode and falsely look like it accepted input. This previously caused a startup-animation capture to be mislabeled as an in-game performance result.

## Runner translation

For Xemu Test Runner plans, represent each delay as an explicit `wait` followed by a `button` action. Map `F` to `LStickRight`. After the final 10-second settle:

1. Capture `race-entry` and require a non-black image.
2. Start the measured gameplay segment.
3. Hold `RTrigger` for the declared fixed duration, currently 30 seconds for the Steam Deck screen.
4. Capture `steady-race` and require a non-black image.
5. End the segment and quit xemu cleanly.

The route was revalidated on Steam Deck with exact xemu main `084de1db6e`, Xemu Test Runner `f82004c37c`, Vulkan/RADV and a fresh HDD seed. Run `20260922-192045257-c8f9251648cb440784deba461cd154c2` reached a visible live race after about 57 seconds and completed the 30-second throttle segment. The older 130-second title wait remains a fallback diagnostic route, not the canonical performance route.

## Evidence gates

A successful process exit is not sufficient. A full-start cell must retain:

- exact xemu source and executable identities;
- exact runner identity;
- fresh HDD seed identity and isolated runtime copy;
- renderer, resolution, cache and worker settings;
- the input plan and measurement-segment boundaries;
- visible race-entry and steady-race captures with non-black-pixel assertions;
- guest frame/progress output and enough telemetry samples for the declared window;
- a runner assessment with correctness passed, evidence complete and comparison eligible.

Inspect the captures before accepting a new route or host. File existence alone cannot prove that the game reached the intended state. Keep raw captures, game data, firmware, EEPROM and disk images in the private evidence store; PRs should carry compact text summaries and run identities.

## Route-change policy

Do not alter the route inside an A/B series. If timing must change for a platform or title revision:

1. validate the new route on an unchanged reference build;
2. prove equivalent race state with the required captures;
3. record a new route revision and retain the old identity;
4. restart the A/B series so every compared cell uses the same route.

Use this full-start route alongside the existing PGR2 snapshot and Morrowind snapshot workloads. Add a new game route only when those established workloads cannot exercise the behavior under test.
