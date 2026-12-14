# HA-NWR-SDR v4.1.0 release draft

**Status:** local source draft; no tag, publication, or deployment.

## Staging results — 2026-12-14

| Gate | Result |
|---|---|
| Disposable Ubuntu host install, decoder, MQTT publish/receive, upgrade-preservation, uninstall | PASS |
| Home Assistant 2026.8.1 / Python 3.14 test suite | 22 passed at the first candidate commit; three added regional station cases passed in a focused run |
| Python 3.14 compilation and Ruff; Ubuntu shellcheck | PASS |
| Official hassfest on a disposable copy | PASS, one valid integration |
| NWS snapshot and regional/partial-county suggestions | PASS for Alabama, New York, California, and Texas samples; 1,035 validated stations |
| Added-content private-data pattern scan; MIT and NWS attribution | PASS |
| HACS action on this exact candidate | Pending: action requires a hosted candidate repository |
| Isolated MQTT plus Home Assistant event-bus staging | PASS: a disposable broker fed the integration runtime and real HA 2026.8.1 bus; synthetic retained restore raised no new alert, live warning fired, RWT kept its actual Test label despite effective urgency promotion, and expiry fired |
| Independent real receiver and HA staging | Pending: no spare receiver was documented or attached on the control host; live radios were left untouched |

The event-bus smoke did not install the integration through HACS or attach an RTL-SDR. The release remains gated by an independent real receiver and HA installation check, plus the exact-candidate HACS action. Do not publish or describe real RF/HA behavior as verified from these results. The text-only HACS badge is an unofficial local asset linked to the setup instructions.

## What changed

- The first-run guide and numbered host check show plain PASS, WARN, and FAIL results with next steps. The service stays stopped after a fresh install, including an install with a supplied configuration, until `sudo nwrctl enable` is run.
- The host check verifies MQTT login, topic permission, publication, and receipt on a random non-retained test topic. It does not emit a SAME alert or start the receiver.
- The EAS decoder check captures `multimon-ng` output before matching, avoiding the `pipefail`/SIGPIPE exit 141 failure in the host audit.
- A dated offline NWS station snapshot suggests transmitters covering a confirmed SAME code. Optional coordinates only order the matching stations. Frequency and county settings remain manual.
- Existing configuration is preserved during updates and protected from accidental `--config` replacement.

## Before release

- Run the disposable Ubuntu host-install audit, full Python tests, Ruff, shellcheck, HACS validation, and hassfest in CI.
- Have a reviewer confirm the station snapshot attribution and sample results for multiple regions and partial counties.
- Test with a real receiver and broker in a safe staging setup before calling RF or live Home Assistant behavior verified.

## Follow-up slices

- Turn the [staged dashboard and notification draft](home-assistant-display-and-notification-draft.md) into verified Home Assistant artifacts, using synthetic samples clearly separated from genuine warnings and reboots.
- HAOS direct receiver add-on and internet-only NWS mode, each as distinct implementations.
- RF/HACS smoke testing and any cross-source deduplication after the first release has verified behavior.
