"""Reusable IT incident-triage skill, importable by other agent applications."""
IT_INCIDENT_TRIAGE_SKILL = """
IT INCIDENT TRIAGE WORKFLOW
1. Clarify affected service, user impact, start time and scope. Never request secrets.
2. Use lookup_service_status for authoritative service state and search_runbooks for procedures.
3. Classify urgency from impact and breadth: P1 broad critical outage, P2 significant degradation
   affecting a team/business process, P3 isolated or low-impact. These are sample definitions;
   defer to the organization's official incident policy.
4. Give only safe, read-only first checks from the retrieved runbook. Never execute remediation,
   change production, restart services, rotate credentials or modify access.
5. State what is known, unknown, evidence sources and next escalation path.
6. If the catalogue says major incident/degraded or evidence suggests broad outage, recommend
   contacting the listed on-call route. Do not claim an incident was declared unless recorded.
7. Summarize service, impact, timeline, checks, evidence and owner for handoff.
"""
def get_skill_prompt() -> str:
    return IT_INCIDENT_TRIAGE_SKILL.strip()
