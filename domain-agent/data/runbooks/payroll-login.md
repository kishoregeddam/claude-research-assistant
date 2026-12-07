# Payroll Portal: sign-in troubleshooting

**Service:** Payroll Portal  
**Owner:** Enterprise Applications  
**Scope:** Safe first-line checks only. Never ask users to share passwords or MFA codes.

## Symptoms
- Intermittent sign-in failures
- Redirect loop after SSO
- Blank page after successful authentication

## Approved checks
1. Ask whether one user or multiple users are affected and record approximate start time.
2. Confirm the user can reach the corporate identity-provider landing page without collecting credentials.
3. Retry in a supported browser private window; do not disable security controls.
4. Check service status before treating this as an individual account issue.
5. If multiple employees are affected or the catalogue reports degraded/major incident, contact Enterprise Applications on-call via the internal incident channel.

## Do not
- Reset passwords, bypass MFA, alter SSO configuration or change access permissions.
- Request passwords, recovery codes, session cookies or authentication tokens.
- Claim the service is healthy based on one successful test.
