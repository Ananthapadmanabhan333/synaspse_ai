from data.database import log_audit

class AuditAgent:
    def __init__(self):
        pass

    def log(self, step: str, details: str, impact: str = "0", reason: str = ""):
        from datetime import datetime
        now = datetime.now().isoformat()
        log_audit(now, step, details, impact, reason)
