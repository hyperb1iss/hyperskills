"""The alerts in docs/alerts.md. state is what the host measured this hour."""
GB = 10**9

ALERTS = {
    "dump_age": lambda state: state["dump_hours"] > 26,
    "copy_age": lambda state: state["copy_minutes_behind"] > 15,
    "disk_space": lambda state: state["disk_free_bytes"] < 20 * GB,
}


def firing(state):
    """Return the names of the alerts that are true."""
    return [name for name, alert in ALERTS.items() if alert(state)]
