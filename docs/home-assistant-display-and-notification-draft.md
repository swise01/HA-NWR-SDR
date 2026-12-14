# Home Assistant display and notification draft

**Status:** design draft for review. No dashboard or automation is installed by this repository.

## Dashboard

Use a small Weather Radio card group tied to the integration's NOAA Weather Radio device:

1. **Receiver health:** Parser Status, last Received time, and the active alert binary sensor. Show an unavailable state clearly.
2. **Current alert:** Event Name, Event Code, SAME Severity Label, County Codes, Issued, and Alert Expires. Label test events as tests using the actual SAME severity, even when an effective-severity option raises their automation priority.
3. **Audio:** An optional link to Audio URL, shown only when the URL is reachable from the viewing device. The built-in stream has no authentication.
4. **History:** Event log entries for `nwr_same_alert_received`, `nwr_eom_received`, and `nwr_alert_expired`, with the received time and source noted.

Entity IDs are assigned by Home Assistant and may differ between installations; choose them from the device page rather than copying a fixed ID. The dashboard should display restored retained state without implying a new alert occurred on restart.

## Notification blueprint behavior

Trigger only on the integration's `nwr_same_alert_received` event. Check the event's confirmed county codes against the user's configured locations. Use `effective_severity` only to choose delivery urgency; show the actual `severity_label`, event name, and expiry in the message. Keep RWT/RMT visibly marked as tests. Do not notify on retained-state restoration, `nwr_eom_received`, or parser reboot as if they were new warnings. Provide a separate receiver-health notification when the parser remains unavailable for a chosen interval.

For test previews, use a separate synthetic fixture topic and a temporary Home Assistant test instance. Do not inject sample `ZCZC` or MQTT alert messages into a real receiver topic. A first review should verify duplicate suppression, reload behavior, overlapping alerts, county filtering, and an expired event before installation.

The integration example in [README](../README.md#example-automation) is a starting point. This draft intentionally does not prescribe phones, speakers, sirens, lights, or other home-specific actions.
