---
<!-- Story Template — copy from here -->
---

## Story 6: Reauth Flow on 401
**Status:** ⏳ Pending

### User Story
> As a user whose API key was revoked or mistyped, I want HA to prompt me to re-enter a new key, so that I can restore the integration without removing and re-adding it.

### Acceptance Criteria
- [ ] When the Story 5 coordinator raises `ConfigEntryAuthFailed`, HA surfaces a reauth flow for that config entry (standard HA mechanism — not a Repair issue).
- [ ] Reauth step presents just the API-key field (base URL is unchanged/pre-filled and not re-editable, since a `401` implies the key is the problem, not the host).
- [ ] Reauth step reuses Story 4's validation logic (same live API call, same `invalid_auth` error on another bad key).
- [ ] On successful reauth, the config entry's stored API key is updated and the coordinator resumes normal polling without requiring an HA restart.

### Implementation Tasks
- [ ] `custom_components/delay_meter/config_flow.py`: add `async_step_reauth` and `async_step_reauth_confirm`.
- [ ] Reuse the same validation call/exception handling as `async_step_user` (Story 4) — no duplicated logic.
- [ ] `strings.json` entries for the reauth step.

### Testing
- [ ] Test: coordinator's `ConfigEntryAuthFailed` triggers a reauth flow for the correct config entry.
- [ ] Test: submitting a valid new key during reauth updates the config entry and clears the auth-failure state.
- [ ] Test: submitting another bad key during reauth shows `invalid_auth` again (flow doesn't exit prematurely).

---
<!-- End of template -->
