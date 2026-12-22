from datetime import datetime
from pathlib import Path


# Progress values are measured along each approach, increasing towards
# the intersection. These positions place the simulated accident
# approximately 200 pixels before the intersection.
ACCIDENT_PROGRESS = {
    "N": 150,
    "S": -570,
    "E": -850,
    "W": 250,
}


class IncidentManager:
    """Manages one manually triggered, simulated road incident."""

    def __init__(self):
        self.active = False
        self.direction = None
        self.progress = None
        self.started_at = None
        self.severity = "NONE"
        self.report_text = ""
        self.affected_vehicles = 0
        self.notification_status = "No active incident"

    def trigger(self, direction):
        if self.active:
            return False

        if direction not in ACCIDENT_PROGRESS:
            raise ValueError("Direction must be N, S, E or W.")

        self.active = True
        self.direction = direction
        self.progress = ACCIDENT_PROGRESS[direction]
        self.started_at = datetime.now()
        self.severity = "ASSESSING"
        self.affected_vehicles = 0
        self.notification_status = "Simulated notification prepared"
        self.report_text = self.generate_report()
        return True

    def stop_progress_for(self, direction):
        if self.active and direction == self.direction:
            return self.progress
        return None

    def update_impact(self, queue_length):
        if not self.active:
            return

        self.affected_vehicles = max(0, int(queue_length))

        if self.affected_vehicles >= 8:
            self.severity = "HIGH"
        elif self.affected_vehicles >= 4:
            self.severity = "MEDIUM"
        else:
            self.severity = "LOW"

        self.report_text = self.generate_report()

    def recommended_authorities(self):
        # Recommendations are illustrative only. They do not contact
        # any real agency or emergency dispatch system.
        if self.severity == "HIGH":
            return "SCDF (medical/fire response if required) + Police"
        if self.severity == "MEDIUM":
            return "Police; SCDF if injuries or medical assistance are involved"
        return "Police / LTA traffic-management review"

    def generate_report(self):
        if not self.active:
            return "No active incident."

        timestamp = self.started_at.strftime("%Y-%m-%d %H:%M:%S")
        return (
            "SMARTFLOW AI - SIMULATED INCIDENT REPORT\n"
            f"Time: {timestamp}\n"
            f"Incident: Simulated road accident\n"
            f"Approach: {self.direction}\n"
            f"Severity: {self.severity}\n"
            f"Vehicles queued behind incident: {self.affected_vehicles}\n"
            f"Recommended response: {self.recommended_authorities()}\n"
            "Status: SIMULATED ONLY - NO REAL AUTHORITY CONTACTED\n"
        )

    def save_report(self):
        if not self.active:
            return None

        folder = Path("reports") / "incident_reports"
        folder.mkdir(parents=True, exist_ok=True)
        filename = self.started_at.strftime("incident_%Y%m%d_%H%M%S.txt")
        path = folder / filename
        path.write_text(self.report_text, encoding="utf-8")
        self.notification_status = f"Report saved: {path.as_posix()}"
        return path

    def clear(self):
        self.active = False
        self.direction = None
        self.progress = None
        self.started_at = None
        self.severity = "NONE"
        self.report_text = ""
        self.affected_vehicles = 0
        self.notification_status = "Incident cleared"
