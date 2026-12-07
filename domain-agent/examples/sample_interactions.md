# Sample interactions

Illustrative fixture-based examples, not live Claude API transcripts.

## 1. Service status
**User (alice):** Is the payroll portal currently degraded?

**Expected tool:** `lookup_service_status({"service_name":"Payroll Portal"})`

**Illustrative answer:** The sample catalogue marks Payroll Portal as degraded with intermittent
sign-in failures affecting a subset of employees. Owner: Enterprise Applications. Severity: P2.
Escalate through the Enterprise Apps on-call channel. The fixture timestamp is 2026-12-07 09:30 UTC.
Source: sample service catalogue. Do not share passwords or MFA codes.

## 2. Troubleshooting
**User (alice):** What should I check first for the payroll login problem?

**Expected tools:** `search_runbooks({"query":"payroll login sign-in failure"})`, then optionally service lookup.

**Illustrative answer:** Confirm whether one or multiple employees are affected and record the
start time. Check access to the corporate identity-provider landing page without collecting
credentials, then retry in a supported browser private window. Because the sample catalogue
reports degradation, escalate to Enterprise Applications if multiple employees are affected.
Do not disable security controls.

## 3. Session continuity
First turn returns an SDK session ID. Continue with:
```bash
python -m domain_agent.cli ask --user alice --session <sdk-session-id> "Two colleagues in my office are affected. What next?"
```
The app resumes the transcript and preserves the earlier turn context.

## 4. Governance denial
```bash
python -m domain_agent.cli policy-demo --user guest
```
Expected: `{"allowed": false, "reason": "User 'guest' is not approved for the IT Operations Agent."}`
The process exits non-zero and makes no model request.
