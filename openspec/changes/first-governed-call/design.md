# Design

## Context

The project is empty: no code and no specs. See proposal.md for the motivation and scope.

Constraints that shape the approach:

- The gateway is self-hosted and open source, for any kind of organisation.
- Europe is the first market, so GDPR and the EU AI Act are the baseline.
- Enforcement must not be bypassable, and the audit record must be complete.

Each decision below is marked **Confirmed** (agreed in discovery) or **Proposed** (a recommended default that has not been explicitly agreed).

## Goals / Non-Goals

**Goals:**

- One outbound call that passes through every checkpoint: request, policy, optional approval, dialling, disclosure, an in-call action, outcome, audit.
- An action path general enough that transfer, booking, business tools and other agents can be added as new kinds of action.
- A record that satisfies both an auditor and a person's right to erasure.

**Non-Goals:**

- Building a speech model or a telephony carrier.
- A general-purpose policy engine.
- A real-time approval flow while a call is running.
- Directory sync, or a web interface.
- Calendar or booking storage inside the gateway.

## Decisions

### 1. The gateway runs the call (Confirmed)

The gateway holds the telephony credentials, places the call, hosts the voice session and proxies every action.

Alternative considered: a control plane that only answers "may I call?" while the agent's own voice stack dials. Rejected because an agent could skip the gateway, and the audit record would depend on what the gateway is told.

```
 agent --> call brief --> gateway --> carrier --> person
                            |
              policy / approval / audit / voice session
```

### 2. The gateway owns the conversation; speech providers are pluggable (Confirmed)

The requesting agent submits a call brief and receives an outcome. It handles no audio. The gateway instructs a speech provider and runs the action loop.

Alternative considered: bridging live audio to the agent's own voice model. Rejected as the main design because the gateway could then only observe what is said, and only see the actions the agent chose to route through it.

The provider interface is kept narrow: audio in, audio out, action requests back to the gateway. A customer's own voice model can later be added as one more provider. Action governance holds for every provider; control over wording is weaker for customer-supplied ones, and policy can restrict which providers a call type may use.

### 3. The call brief is the central object (Proposed)

A brief carries:

- who is called, and who that person is
- the purpose, as a named call type
- the requesting agent and the organisation it acts for
- instructions and the questions to ask
- the lawful basis, and a consent reference where one is required
- which actions the call may use
- what counts as done, and what to return
- limits: maximum duration, retries, calling window

Policy evaluates it, approvers read it, and the audit record starts with it.

### 4. One action path, with three policy outcomes (Proposed)

Every in-call action goes through the same sequence: request, policy check, execute, log. The check can answer:

- **allow**: the action is executed and logged
- **deny**: the agent is told the action is not permitted
- **hold**: reserved for later human approval during a call; not returned in this change

This change ships one action, recording answers. Later actions (transfer, booking, business tools, other agents) plug into the same path.

Alternative considered: separate handling for built-in abilities and for tools. Rejected because booking is already a tool call, so two paths would duplicate the governance logic.

### 5. Human approval happens before the call only (Proposed)

Nobody is waiting before a call, so an approver can take minutes. During a call, policy decides alone.

Alternative considered: approving individual actions mid-call. Deferred, because it needs a real-time approver interface, timeout rules and filler behaviour for the agent, and none of the first actions carry enough risk to need it. The reserved "hold" outcome keeps the door open.

### 6. Refuse when a policy decision cannot be reached (Proposed)

If the policy check fails, times out or is unavailable, the call or action is refused and the refusal is logged.

### 7. Policy is a declarative, versioned file (Proposed)

Policy is written as a file with a fixed set of rule types: who may be called, when, for which purposes, with which providers and regions, and whether approval is required. Every audit entry records the policy version that produced the decision.

Alternative considered: embedding a general policy engine. Deferred until the fixed rule types prove too narrow; a file is easier for a compliance officer to read and review.

### 8. Telephony uses the organisation's own carrier account, through an adapter; Telnyx first (Confirmed)

The organisation brings its own carrier account. The gateway asks the carrier to place the call and receives the call's audio as a live stream, so it does not implement the phone protocol itself. The carrier sits behind an adapter; Telnyx is the first one, because a proof of concept with it already exists.

Alternatives considered:

- Connecting to any carrier over SIP from the start. Deferred to a later adapter: it means either implementing the phone protocol in the gateway or running a media server beside it.
- A media server (LiveKit) between carrier and gateway. Not needed for phone-only calls, and it adds parts for a self-hoster to run. It becomes worthwhile if browser or app calls are added.

### 8a. Answering machines (Confirmed)

When a machine answers, the gateway hangs up without leaving a message, records the result as answering machine, and counts it as an attempt against the retry limit. Leaving a message would speak personal details to whoever plays it back, so it is left to a later, policy-controlled option.

### 9. AI disclosure is on by default and enforced by the gateway (Proposed)

The agent states at the start of every call that it is an AI. Because the gateway owns the instructions, this does not depend on the requesting agent.

### 10. The audit log and call content are stored separately (Proposed)

```
 audit log (append-only, tamper-evident)      call content (erasable)
   event, time, actor, decision,       ref      number, identity,
   policy version, content fingerprint -----> transcript, answers,
   no personal content                        retention period per call type
```

Erasing a person's content leaves the log intact: it still shows that a call was requested, who approved it, and what actions were taken, without saying to whom or what was said.

Each call has its own random secret, stored with the call content and mixed into every fingerprint of that content. Erasing the content erases the secret, after which a fingerprint in the log cannot be tested against a guess. Without this, the fingerprint of a phone number could be reversed by trying every possible number. (Confirmed)

Alternative considered: a single immutable record. Rejected because it cannot honour an erasure request.

### 11. Outcome and transcript are kept; audio recording is off by default (Confirmed)

Audio is the most sensitive data the gateway could hold, and recording has notice and consent rules that vary by country. Turning recording on per call type, with an announcement, is left to a later change.

### 12. Outbound calls only (Proposed)

The problem being solved is agents dialling out. Inbound calls are a later change.

### 13. One HTTP API; MCP and CLI are clients of it (Confirmed)

The HTTP API is the only entry point. The MCP tool and the CLI call it, so a brief is checked and logged the same way however it arrives.

```
 agent (code) ------> HTTP API <------ CLI (testing, operators, approvers)
 agent (LLM) --> MCP tool --^
```

Submission is asynchronous, because approval can take minutes: submitting returns a call ID at once, and the outcome is fetched later or pushed to a callback address supplied with the brief.

The CLI also serves approvers and operators, so no web interface is needed in this change.

Alternative considered: separate handling per interface. Rejected because governance would have to be proven three times.

### 14. Roles are permission bundles; policy routes each approval to a group (Proposed)

Roles are named bundles of permissions. The gateway ships a starting set that an organisation can rename or replace:

| Role | Can |
|---|---|
| Requester | Submit briefs and read the outcomes of their own calls. Agents hold this role. |
| Approver | See pending briefs routed to them; approve or reject with a reason |
| Policy admin | Change policy |
| Auditor | Read the audit log; nothing else |
| Privacy officer | Look up and erase a person's call content |
| Operator | Configure carrier, speech providers and the gateway itself |

Who approves a given call is decided by policy, not fixed in configuration. A rule names a group and can depend on anything in the brief. Rules around the decision:

- Whoever launched the request cannot approve it.
- An unanswered request expires after a set time and the call is refused.
- The approver sees the full brief and the rule that triggered approval.
- The approver's identity, decision and reason are written to the audit log.

Each group has a notification destination (for example a shared mailbox or a chat channel). The gateway notifies that destination and checks membership when someone tries to decide, so it does not need to know a group's members in advance.

Alternative considered: a fixed list of approvers per call type. Rejected because it goes stale whenever teams change.

### 15. Single sign-on, with groups read at sign-in (Confirmed)

People sign in through the organisation's identity provider over OIDC, which covers Microsoft Entra ID (Active Directory), Okta, Google, Keycloak and most others. The groups listed in the sign-in result decide roles and approval rights, so membership is read fresh from the directory each time.

A configuration file of users, tokens and groups is supported as a second identity source, so the gateway can be tested without a directory. Agents do not use single sign-on; they authenticate with their own credentials.

Alternative considered: full directory sync (SCIM push, or LDAP for on-premises Active Directory) in this change. Deferred: approval routing works without it, and it is a second integration to build and operate. It is what later enables per-person notifications, an approval inbox and immediate removal of leavers.

### 16. Python, with Pipecat for the voice pipeline (Confirmed)

The whole gateway is written in Python, so contributors need one language. The voice session is a Pipecat pipeline, which handles turn-taking, interruptions, speech providers and action requests, and can take audio directly from the carrier's stream.

Alternatives considered:

- Go, with the phone protocol implemented in the gateway. Rejected once the carrier streams audio: the main reason for it disappears, and the voice ecosystem is in Python.
- LiveKit Agents for the pipeline. Comparable, but it brings the LiveKit media server with it; Pipecat is not tied to one transport.

### 17. Control side and voice workers are separate roles in one codebase (Confirmed)

```
 agent --> brief --> control (API, MCP, CLI)      policy, approval,
                       | places call   ^          audit, call content,
                       v               |          carrier credentials
                    carrier <-audio-> voice worker (Pipecat)
                       |               |
                    person          speech provider
```

The control side holds the carrier credentials, policy, approval, the audit log and call content. Voice workers run conversations and can affect anything only by sending an action request to the control side. Workers have no direct access to the database or the carrier account.

This keeps the single action path enforceable and lets workers be added as call volume grows.

Alternative considered: one process doing everything. Simpler to start, but a fault or compromise in the conversation code would then sit beside the credentials and the log.

### 18. PostgreSQL is the system of record (Confirmed)

A million calls a day is about twelve a second; at a hundred events per call that is roughly 1,200 writes a second, within reach of one well-sized server. Three choices matter more than the engine:

- **One integrity chain per call.** A single chain for the whole log would force every event in the system to be written in sequence. Per-call chains write in parallel, and a periodic summary entry over the chains makes the removal of a whole call detectable.
- **Tables split by time period.** Retention removes a whole period at once.
- **Transactions.** A log entry and the state change it records succeed or fail together, which is how "nothing proceeds unrecorded" is met.

Alternative considered: an event-streaming or analytics database. Faster at raw volume, weaker at transactional guarantees. A copy can be streamed to one later for reporting without changing the system of record.

### 19. Simulated carrier and speech adapters (Proposed)

A fake carrier and a text-driven fake conversation let a complete governed call run from the CLI with no phone line and no provider account. They are built first, since every governance scenario in the specs can be tested against them.

### 20. Code and specs share one repository (Confirmed)

The gateway's code lives in the same repository as its OpenSpec files, under version control, so a change and its implementation land together. The folder is renamed so its name no longer suggests it holds specs only.

Alternative considered: a specs-only repository with the code elsewhere. Rejected because specs and code would drift apart without a shared history.

## Risks / Trade-offs

- [Pipecat and the Telnyx audio stream may not behave as assumed; both change quickly] → Start with a trial call through Telnyx and Pipecat before building on them, and keep both behind adapters.
- [Starting with one carrier ties early adopters to Telnyx] → The adapter boundary is in place from the start; a generic SIP adapter is the next one.
- [Voice workers are a second component to deploy] → They ship from the same codebase and image as the control side, started in a different role.

- [Groups are only as fresh as a person's last sign-in, so someone removed from a group keeps approval rights until their session ends] → Keep sessions short; directory sync in a later change closes the gap.
- [Very large organisations can exceed the number of groups a sign-in result carries] → Document the limit and how to filter the groups sent; directory sync removes it.
- [A shared notification channel means anyone watching it sees pending briefs, which contain personal data] → Notifications carry a link and a summary without personal content; the brief itself is shown only after sign-in.

- [The regulatory reading is an engineering interpretation, not legal advice] → Have a lawyer review the GDPR and AI Act mapping before any compliance claim is published.
- [Speech providers and carriers process personal data, possibly outside the EU] → Policy restricts providers and regions per call type; the first supported provider should offer EU processing.
- [Owning the conversation means integrating speech providers, which is a larger build than a pure control plane] → Keep the provider interface narrow and support one provider in this change.
- [A fixed set of policy rule types may be too limiting for some organisations] → Record the policy version on every decision so the format can evolve; revisit a general engine once real policies exist.
- [Transcripts can contain sensitive data, such as health details mentioned in passing] → Retention is set per call type and erasure is supported from the start.
- [Without in-call approval or transfer, this first call has no human escape route mid-call] → The only action in this change has no side effect; transfer is the next change.
- [Tamper evidence adds complexity to storage and export] → Accept it now; retrofitting integrity onto an existing log is harder than starting with it.

## Open Questions

Nothing remains that blocks writing the specs. Safe to settle later:

- Which notification destinations are supported first (email, chat, a generic callback).
- How agent credentials are issued and rotated.
- Which speech provider is supported first.
- The exact file syntax for policy.
- How the audit log is exported for an auditor.
