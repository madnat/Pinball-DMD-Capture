# Pinball DMD Capture development reconciliation

8 December 2026. This baseline preserves the separate firmware families, reviewed source, diagnostic tooling and evidence summaries required before Pinball Connect interface design.

## Workspaces and Git provenance

The only GitHub repository found for these implementations was `madnat/Pinball-DMD-Capture`. GitHub refs were fetched and the four heads confirmed independently. Paths in the next table are under `~/Documents/PlatformIO/Projects` unless otherwise specified. Ahead and behind counts are against the corresponding GitHub branch, or `origin/main` for the local trace branch.

| Workspace / branch | Original tip | Ahead / behind | Working state and purpose |
|---|---|---:|---|
| `Pinball-DMD-Capture` / `feature/v1.2a-acquisition` | `8a8d0d10cccab54e51a6b5432fbf01a322859b90` | 0 / 0 | Clean. The firmware snapshot is V1.2g CPU timing diagnostics despite the branch name. |
| Same repo / local `main` | `4b2309403dd1a49efc7c16ad4fbd2e2a8ed59c79` | 0 / 10 | Inactive. GitHub main is `415ef81657a8e3d2a3e776f7c29c53620bba6e26`. |
| `Pinball-DMD-Capture-automation` / `feature/separate-experiments-automation` | `72e9692dc2384ede4f638efa5418668b89b78bcc` | 0 / 0 | Clean linked worktree. Already integrated in GitHub main through PR #2. |
| `Pinball-DMD-Capture-attract-sequence` / `experiment/esp32-attract-sequence-recovery` | `334cd0b44cc386b1fcdf10a34bfe0e7598102a0d` | 0 / 0 | Linked worktree with 10 tracked changes and 14 untracked files. Adds WebSocket phase and idle-display experiments plus descriptor, discard, startup and signal-loss diagnostics. |
| `/private/tmp/Pinball-DMD-Capture-rd-phase-trace` / `experiment/esp32-rd-phase-trace` | `415ef81657a8e3d2a3e776f7c29c53620bba6e26` | 0 / 0 | Registered worktree path absent, entry marked prunable. Branch retained. |
| `DMDDecoder` | — | — | Empty original task directory. The isolated review clone is now in its `reconciliation/` subdirectory. |

Standalone sources have no branch, Git commit, upstream or Git status. `ESP32_DMA_Investigation_V1`, `V2`, `V3`, `V4`, `V4a` and `V4b` are predecessor PlatformIO experiments, including a separate ESP32 boot check under V4. They remain local as historical snapshots. `ESP32_DMA_Investigation_V4c` contains the base TTGO DMA implementation, D1 USB and MQTT recognisers, v0.1 firmware, host replay, MQTT timing variants, USB bridge, local Home Assistant binary-frame add-on and Rev A EasyEDA design. Its independently buildable snapshot lives under [esp32-v4c-recogniser-lab](../experiments/esp32-v4c-recogniser-lab/README.md).

Three standalone workspaces in `~/Documents/ChatGPT/Pinball DMD Capture` were imported under `experiments/websocket-lab/`. `ttgo_dmd_mirror` explores RCLK qualification, Wi-Fi ordering, deferred timestamps and ISR timing. `ttgo_ws_test` sends a synthetic four-shade display pattern. `windows_pac_bridge` adapts emulator output to the WebSocket receiver and depends on separately installed external components. No ROM, PAC, colourisation library or artwork was copied. The older `dmd-debug`, pattern generators, `dmd-sender`, `dmd-receiver-tft` and Bobacock emulator folders are bench/support projects outside the reviewed firmware lineage.

The new branch `development/reconciliation-2026-12-08` was cut from the published attract branch, which already contains all of GitHub main. It imports the dirty worktree and keeps the source variants in independent project directories. No original worktree or branch was switched or overwritten. There are no outstanding Git merge conflicts. Review which TTGO variant to support before consolidation.

## Chronology and operational baseline

| Date | Evidence and outcome |
|---|---|
| 14 Nov | TTGO V4c DMA stopped at 1,914 of 4,096 frames on an RD phase error. |
| 17–27 Nov | Attract hashes, binary exports and continuous replica enabled fixture and Freezy validation. A corrected-wiring 27 November WebSocket run streamed for 62.54 seconds, with 10,581 refreshes, 3,526 gray frames, 2,443 sends and one recoverable continuity error. The idle-display trial and the restored prior image encountered core-1 startup watchdogs with the cabinet off. The idle animation and reliable startup remain unverified. |
| 29 Nov | Mac replay verified 4,096 QoS 1 broker frames at 122.08 fps. On the TTGO, radio-off and snapshot runs reached 4,096; Wi-Fi idle and live MQTT interfered with DMA handoff. Radio-off capture plus USB forwarding at 115200 passed 4,096 checked frames and all 512 scheduled samples reached the broker with valid CRC and order. |
| 29–30 Nov | Fish Tales v0.1 and host replay recognised score and selected gameplay displays. Signal tap and shifter investigation restored usable activity. Recorded gameplay established a separate TOTAL BONUS screen and a 16,660,690 post-bonus score. |
| 6 Dec | D1 clone moved DCLK to GPIO22. Cabinet power and a corrected connector resolved observed startup power faults. A ten-second delay and first MQTT connection gate enabled repeatable startup in the recorded trials. |
| 6 Dec | Latest D1 MQTT variant identified three consecutive single-player games. Two finals matched, one comparison has an uncertain manual transcription. Acquisition stopped around shutdown at 102,324 processed frames with zero worker errors and an RCLK timeout. The 109,800-frame target and live multiple-bonus behaviour remain open. |

Use the D1 MQTT snapshot for the latest cabinet-proven recognition and acquisition combination, the V4c radio-off sampled USB bridge for the verified TTGO 4,096-frame transport path, and the published attract worktree lineage for the separate recovery and Freezy experiments. The most recent TTGO idle-display changes remain experimental. Technical and raw evidence references appear in the [TTGO journal](../experiments/esp32-dma-v4c/docs/ENGINEERING_JOURNAL.md), [D1 engineering journal](../experiments/esp32-v4c-recogniser-lab/docs/ENGINEERING_JOURNAL.md), and [D1 technical journal](../experiments/esp32-v4c-recogniser-lab/docs/TECHNICAL_JOURNAL.md).

## Local validation

PlatformIO Core 6.1.13 for this reconciliation, Espressif32 6.3.2, Arduino and esp32dev. The archived cabinet flash used PlatformIO 6.2.0. Build command `pio run -d <project> -e <environment>`. For credential-dependent examples, populate the ignored local header from the supplied example for compilation. The standalone WS pattern test requires a local `dmd_ws_local.h` defining `DMD_WS_WIFI_PASSWORD` even for a compile-only check. Full command outputs remain under `DMDDecoder/validation`. Builds used local placeholder configuration and are separate from the archived cabinet binary.

| Project and environment | RAM bytes | Flash bytes | Result |
|---|---:|---:|---|
| Root, `ttgo_tdisplay` | 22,424 | 268,849 | Pass |
| V1.2g snapshot, `ttgo_tdisplay` | 23,480 | 264,921 | Pass |
| Attract, `ttgo_tdisplay` | 24,172 | 286,965 | Pass |
| Attract WS, `ttgo_tdisplay_dmd_replica_ws_idle_display` | 45,904 | 300,077 | Pass after publication-default substitution |
| Standalone V4c, `ttgo_tdisplay` | 24,172 | 286,961 | Pass |
| D1, `d1_mqtt` | 46,376 | 888,485 | Pass |
| D1 USB, `d1_clone` | 24,204 | 290,221 | Pass |
| Frozen v0.1, `recognizer_v01` | 24,204 | 290,221 | Pass |
| Sampled USB bridge, `usb_115200` | 24,188 | 288,749 | Pass |
| V4c MQTT diagnostic, `radio_off` | 24,188 | 288,165 | Pass |
| V4c MQTT live, `ttgo_tdisplay` | 24,188 | 287,457 | Pass |
| Standalone mirror, `ttgo_dmd_mirror` | 66,220 | 744,469 | Pass |
| Standalone WS test, `ttgo_tdisplay` | 49,740 | 852,429 | Pass |

The TFT_eSPI compile reported the existing undefined `TOUCH_CS` warning in the WS idle-display configuration. The initial build attempt hit the managed PlatformIO cache write restriction and the isolated cache lacked the pinned SCons version. Dependency installation and rerun resolved both. No firmware upload, serial attachment or hardware action was part of validation.

Python unittest discovery passed 43 tests in the attract project, six in V4c and 44 in the standalone mirror. The C++ WS pattern/protocol test exited successfully. The earlier host recogniser replay returned 46 messages from 4,126 CRC-checked samples. The Mac run reported mean 5.73 µs and maximum 50.46 µs per recognition call. These timings describe one historical recording on the host. The latest D1 implementation has separate archived replay evidence. All eight D1 source/configuration entries matched the recorded SHA-256 manifest. The remaining firmware permutations and Windows/HA integration were outside this compile and test set.

## Publication review and retained evidence

The branch excludes local Wi-Fi and MQTT headers, diagnostic recordings, firmware binaries, scope traces, emulator dumps, generated builds and third-party colour assets. Publication copies use documentation-only addresses and Wi-Fi placeholders in the WS code, test helpers and journals. The Windows bridge defaults to loopback; configure the bind address explicitly where required. These substitutions leave the original source and tested binary manifests intact in their original directories. The nested lab CI workflow is archived with the standalone snapshot. GitHub Actions discovers workflows from the root only.

- `ESP32_DMA_Investigation_V4c/diagnostics/` holds the roughly 43 MB replay, broker JSONL, cabinet power scope measurements, original firmware binaries and investigation logs. The final run is `fishtales-d1-mqtt-test-20261206T195111Z.jsonl`.
- `Pinball-DMD-Capture-attract-sequence/experiments/esp32-dma-v4c/diagnostics/` holds roughly 321 MB of Fish Tales/Freezy recordings, DMA continuity, WebSocket and power-transition evidence.
- The standalone WS workspaces and their parent ChatGPT project folder retain mirror/startup logs, receiver analysis and probe captures. Earlier patches, recovery ZIPs and peripheral journal copies remain in Downloads.
- The pre-existing Git history is retained. Network examples visible in historical commits predate reconciliation. The review covered the proposed tree and new files, with explicit checks for local config, credentials, compiled images, assets and oversized recordings.

## Pinball Connect Revision 0.1

At the time of the original reconciliation, the local archive was unavailable. Subsequently, the original seven Revision 0.1 Markdown files were published directly from ChatGPT through [PR #5](https://github.com/madnat/Pinball-DMD-Capture/pull/5), with their Git blob hashes verified against the originals. All seven files (PC-001 through PC-005, README and CHANGELOG) are now present on `main` under [docs/pinball-connect/](pinball-connect/README.md). The archive recovery and publication action is closed; the specifications remain drafts for review.

## Next steps

1. Review and approve which TTGO acquisition and recovery experiments to carry forward. Keep the D1 MQTT score recogniser and the TTGO Freezy stream independently reproducible.
2. With separate hardware authorisation, collect matched pixels, serial diagnostics and MQTT for a full D1 run, cabinet shutdown, an outage/reconnect, and a multiple-bonus game. Preserve an unambiguous score comparison and validate observation loss.
3. Using the published [Revision 0.1 specifications](pinball-connect/README.md), agree the observation envelope, identity, boot and capture epochs, ordering and loss semantics against the [readiness assessment](PINBALL_CONNECT_INTERFACE_READINESS.md).
