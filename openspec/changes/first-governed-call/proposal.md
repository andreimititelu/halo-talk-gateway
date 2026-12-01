# Proposal

## Why

AI agents can now hold natural phone conversations, but organisations cannot safely let them dial out: nothing governs who an agent calls, when, what it may do during the call or who approved it, and there is no reliable record afterwards. halo:talk gateway is an open-source, self-hostable control layer that closes this gap, and this change builds the thinnest call that passes through every governance checkpoint, so the whole path is proven end to end before more abilities are added.

## What Changes

This is the first change in an empty project. It introduces one complete governed outbound call:

- An agent submits a **call brief** (who to call, purpose, instructions, questions to ask, lawful basis, limits) instead of dialling by itself.
- Briefs can be submitted, and outcomes fetched, through an **HTTP API**, an **MCP tool** or a **CLI**. All three follow the same path through policy, approval and audit.
- **People and agents have identities and roles.** People sign in through the organisation's single sign-on, and their directory groups decide what they may do, including which calls they may approve. Agents authenticate with their own credentials.
- **Policy** evaluates the brief before anything is dialled and allows it, denies it, or requires human approval. If a policy check cannot complete, the call is refused.
- An optional **human approval** step happens before the call. Policy names the group that must approve; a member of that group sees the brief and approves or rejects it.
- The **gateway places the call itself**, over the organisation's own carrier. Agents never hold telephony credentials.
- The **gateway owns the conversation**. It runs the voice session through a pluggable speech provider and tells the person at the start that they are talking to an AI.
- During the call the agent can take one kind of **action**: asking questions and recording the answers. Every action request is checked by policy and logged before it takes effect.
- Every request, decision, approval, action and outcome is written to a **tamper-evident audit log** that holds no personal content.
- **Call content** (number, identity, transcript, answers) is stored separately, kept for a period set per call type, and can be erased without breaking the audit log. Audio recording is off by default.

Out of scope for this change, planned for later ones:

- Transfer to a human and booking actions
- Business-registered tools and other agents used as tools
- Human approval during a call
- Inbound calls
- Directory sync (SCIM or LDAP), per-person approval notifications and an approval inbox
- Approval by more than one person, and escalation when a request goes unanswered
- A web interface
- Audio recording (the default-off behaviour is in scope; turning it on is not)

## Capabilities

### New Capabilities

- `call-requests`: Submitting a call brief, validating it, and tracking the call through its lifecycle from request to recorded outcome.
- `call-policy`: Declarative, versioned rules that decide whether a call may be placed and whether an in-call action may be taken, including refusal when a decision cannot be reached.
- `call-approval`: Human approval or rejection of a call brief before the call is placed, routed by policy to a group, with expiry and no self-approval.
- `access-control`: Identities for people and agents, roles as bundles of permissions, single sign-on, and group membership used to authorise actions.
- `telephony`: Placing outbound calls through the organisation's own carrier, with credentials held only by the gateway.
- `voice-session`: The gateway-run conversation: speech provider selection, the instructions given to the provider, and the mandatory AI disclosure.
- `call-actions`: The single path through which every in-call action is requested, checked, executed and logged; the first action is recording answers to questions.
- `audit-log`: The append-only, tamper-evident record of every request, decision, approval, action and outcome, free of personal content.
- `call-content`: Storage, retention and erasure of the personal content of a call (identity, transcript, answers), held apart from the audit log.

### Modified Capabilities

None. No specs exist yet.

## Impact

- **Code:** none exists yet; this change creates the first implementation of the gateway.
- **External dependencies:** a carrier account supplied by the deploying organisation (Telnyx is supported first), at least one speech model provider, and optionally the organisation's single sign-on provider (any OIDC provider, including Microsoft Entra ID).
- **Interfaces:** a new HTTP API, an MCP tool and a CLI, the latter two being clients of the API.
- **Regulatory:** the design targets European deployments, with GDPR and the EU AI Act as the baseline. The deploying organisation is the data controller; the halo:talk project handles no call data. Compliance claims need legal review before they are published.
- **Later changes:** the action path, the reserved "hold" policy outcome and the split between audit log and call content are shaped now so that transfer, booking, business tools, agent-to-agent calls and in-call approval can be added without redesign.
