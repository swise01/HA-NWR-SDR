# HA-NWR-SDR v4.1.0 release draft

**Status:** local source draft; no tag, publication, or deployment.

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
