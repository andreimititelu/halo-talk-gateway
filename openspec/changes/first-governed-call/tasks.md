# Tasks

Assumptions made where design.md left a question open. Change them here before starting the group concerned:

- Policy is written in YAML (group 5).
- Approval notifications go to a generic callback address first; email and chat destinations come later (group 7).
- The first speech provider is chosen in task 1.3, after the trial call.

## 1. Trial call and project setup

- [ ] 1.1 Rename the project folder so it no longer says "spec" (for example `halotalk-gateway`), initialise version control in it, and commit the existing OpenSpec files; verify `git log` shows the commit and `openspec validate first-governed-call --strict` still passes
- [ ] 1.2 Place a trial outbound call through Telnyx and Pipecat to a test phone, with the agent speaking and hearing; record findings (audio stream behaviour, delay, answering-machine detection, result codes) in `docs/trial-call.md`
- [ ] 1.3 Choose the first speech provider, requiring EU processing, from the trial results; record the choice and reason in design.md and remove it from Open Questions
- [ ] 1.4 Create the Python project with two entry points, control and voice worker; verify both start and print their version
- [ ] 1.5 Set up formatting, type checking, the test runner and CI; verify CI passes on a placeholder test
- [ ] 1.6 Add database migrations and a local PostgreSQL container for development; verify a migration applies and rolls back cleanly
- [ ] 1.7 Implement configuration loading from file and environment with secrets masked; verify a test that prints the loaded configuration shows no secret values

## 2. Audit log

- [ ] 2.1 Implement the entry format and append operation with one integrity chain per call; verify a test that consecutive entries for a call link correctly
- [ ] 2.2 Implement the transaction helper that commits a state change and its audit entry together; verify a test where a failed audit write rolls back the state change
- [ ] 2.3 Restrict the database role used by the gateway so audit rows cannot be updated or deleted; verify a test where both attempts are refused by the database
- [ ] 2.4 Split audit tables by time period and apply the audit retention period; verify a test that an expired period is removed and a current one is kept
- [ ] 2.5 Write periodic summary entries across the per-call chains; verify a test that removing every entry of one call is detected
- [ ] 2.6 Implement verification that reports the first failing entry; verify tests for an altered, a removed, an inserted and a reordered entry, and for an untouched log
- [ ] 2.7 Implement queries by call ID and by period, and an export that carries what is needed to verify it offline; verify an untampered export verifies on its own and an altered one fails
- [ ] 2.8 Write the auditor guide in `docs/audit-log.md` covering events, entry fields, verification and export; verify its commands run as written

## 3. Access control

- [ ] 3.1 Implement identities for people and agents, permissions, and the six default roles; verify tests that each role holds exactly its permissions
- [ ] 3.2 Implement the file-based identity source for users, credentials and groups; verify a file-defined user can authenticate with no identity provider configured
- [ ] 3.3 Implement agent identities with a required responsible person, credential issue and revocation; verify tests that creation without a responsible person fails and a revoked credential is refused
- [ ] 3.4 Implement OIDC sign-in with groups read from each sign-in and a configurable session lifetime; verify against a local test identity provider that group changes take effect at the next sign-in and an expired session is refused
- [ ] 3.5 Implement the group-to-role mapping and organisation-defined roles; verify tests for a mapped group and a custom combined role
- [ ] 3.6 Enforce permissions on every operation and record refusals in the audit log; verify tests that an auditor cannot submit a brief, a requester cannot read the log, an identity with no role can do nothing, and each refusal is logged
- [ ] 3.7 Write `docs/sign-in.md` covering identity provider setup with a Microsoft Entra ID example, group limits and session lifetime; verify the example configuration loads

## 4. Call content

- [ ] 4.1 Implement the content store for number, identity, brief, transcript and answers, with a random secret per call; verify a test that none of these fields appears in any audit table
- [ ] 4.2 Implement fingerprints keyed with the per-call secret; verify tests that a fingerprint matches its content while the secret exists and cannot confirm a guessed phone number once the secret is deleted
- [ ] 4.3 Implement verification of stored content against its audit fingerprint; verify tests for unchanged and altered transcripts
- [ ] 4.4 Implement retention per call type with an organisation default, and the job that deletes expired content and logs it; verify tests for both a call type with its own period and one without
- [ ] 4.5 Implement erasure of everything held about a person, logged by call ID without their identity; verify a test with three calls to one number
- [ ] 4.6 Implement the access-request export of everything held about a person; verify it returns transcripts and answers for every call to a number
- [ ] 4.7 Enforce content access rules for requesters, approvers, privacy officers and auditors; verify tests that an auditor is refused a transcript, an approver is refused a brief after deciding, and an erased call returns its state with no content
- [ ] 4.8 Write `docs/data-handling.md` for privacy officers covering what is stored, where, retention, access requests and erasure; verify its commands run as written

## 5. Policy

- [ ] 5.1 Define the YAML policy format and its validation, with errors that say what is wrong; verify tests that malformed and inconsistent policies are rejected
- [ ] 5.2 Implement policy versions, activation restricted to permitted identities, and keeping the previous version when a new one is invalid; verify tests for each, and that a change is logged
- [ ] 5.3 Implement evaluation returning allow, deny or require approval, denying by default and naming the deciding rule; verify tests for an unknown call type and for each rule condition (requester group, destination country, hours in a time zone, lawful basis, speech provider and region)
- [ ] 5.4 Implement the do-not-call list and its check; verify a test that a listed number is denied whatever other rules allow
- [ ] 5.5 Implement the consent rule for call types marked as marketing; verify tests with and without a consent reference
- [ ] 5.6 Implement refusal when evaluation fails or times out; verify a test that an evaluator error yields a denial with that reason
- [ ] 5.7 Implement evaluation of in-call actions with allow and deny, keeping hold as a reserved result that is never returned; verify tests for permitted and forbidden actions
- [ ] 5.8 Write `docs/policy.md` with the rule reference and a complete example policy; verify the example loads and validates

## 6. Call requests and HTTP API

- [ ] 6.1 Implement the call brief format and validation that names every invalid field; verify tests for a missing lawful basis and for several invalid fields at once
- [ ] 6.2 Implement the call record and its states, with final states that cannot change; verify tests for the allowed sequence and for refused transitions out of a final state
- [ ] 6.3 Implement the HTTP API to submit a brief, fetch state and outcome, and cancel, with the requester taken from the credentials; verify tests that submission returns an ID at once, another requester's call is refused, and a brief claiming a different requester does not record that requester
- [ ] 6.4 Connect submission to policy and the audit log; verify tests that an allowed brief proceeds, a denied one returns its reason, and one needing approval waits
- [ ] 6.5 Enforce the calling window and expire calls whose window closes before dialling; verify a test where the window closes during approval
- [ ] 6.6 Implement cancellation before dialling; verify tests that it succeeds while awaiting approval and is refused during a call
- [ ] 6.7 Implement the outcome callback carrying only call ID and state; verify tests for its payload and that an unreachable address leaves the outcome unchanged
- [ ] 6.8 Publish the HTTP API reference; verify it lists every route the gateway serves

## 7. Approval

- [ ] 7.1 Create approval requests and configure a notification destination per group; verify tests that the group is notified and that a group with no destination causes a denial
- [ ] 7.2 Send notifications to a callback address with no personal content; verify a test that the payload holds the call ID and call type and no number, name, instructions or questions
- [ ] 7.3 Implement listing pending requests for the approver's groups and viewing the brief with the triggering rule; verify tests that requests for other groups are not listed
- [ ] 7.4 Implement decisions: group membership checked at decision time, no decision by the submitter or the agent's responsible person, a reason required to reject, the first decision final; verify a test for each rule and that every accepted decision is logged with identity, reason and time
- [ ] 7.5 Expire undecided requests after the period set by policy; verify a test that an expired request cannot be approved
- [ ] 7.6 Re-evaluate policy after approval and before dialling; verify a test where a number is added to the do-not-call list during approval and the call is not dialled
- [ ] 7.7 Write `docs/approvals.md` for approvers; verify its commands run as written

## 8. Simulated adapters and CLI

- [ ] 8.1 Define the carrier adapter boundary (place a call, stream audio both ways, report the result, hang up) and a simulated carrier with scriptable results; verify tests that each result can be produced: answered, answering machine, no answer, busy, declined, invalid number, carrier failure
- [ ] 8.2 Define the speech provider adapter boundary and a text-driven simulated conversation; verify a scripted conversation runs to completion in a test
- [ ] 8.3 Implement CLI sign-in (identity provider and file-based) and commands to submit a brief from a file, show status and cancel; verify each against a local gateway
- [ ] 8.4 Implement CLI commands for approvals, policy validation and activation, audit verification and export, and content lookup and erasure; verify each against a local gateway
- [ ] 8.5 Write `docs/quickstart.md` running a complete simulated call from the CLI; verify every command in it runs as written on a fresh checkout

## 9. Telephony

- [ ] 9.1 Implement dialling only for authorised calls, with policy re-evaluated and the audit entry written before every attempt; verify tests on the simulated carrier that denied and pending calls are never dialled and that a failed audit write prevents dialling
- [ ] 9.2 Implement result handling and retries within the brief's limit and calling window, hanging up on answering machines without speaking; verify tests for retry after no answer, limit reached, no retry after declined or invalid number, and answering machine on the last attempt
- [ ] 9.3 Present the caller number from operator configuration; verify a test that a brief cannot set it
- [ ] 9.4 Implement the Telnyx adapter: place the call, receive the audio stream, hang up, and map its results including answering-machine detection; verify with a real call to a test phone and a call to a voicemail box
- [ ] 9.5 Keep carrier credentials out of every response, notification and log; verify a test that scans API responses and log output for the credential values
- [ ] 9.6 Fail the call with a stated cause when the carrier is unreachable; verify a test on the simulated carrier
- [ ] 9.7 Write `docs/telnyx.md` on connecting a Telnyx account; verify the steps produce a working call on a fresh setup

## 10. Voice session and actions

- [ ] 10.1 Implement the voice worker role, which receives call assignments from the control side and holds no database or carrier credentials; verify a deployment test that the worker cannot connect to the database
- [ ] 10.2 Build the Pipecat pipeline with the first speech provider adapter, using only a provider that policy permits; verify a test that an unavailable permitted provider fails the call without falling back to another
- [ ] 10.3 Assemble the agent's instructions from the brief (language, purpose, questions) with a gateway-owned AI disclosure as the opening; verify scripted tests that the disclosure comes first and survives a brief telling the agent to pose as a human
- [ ] 10.4 Implement the required conversation behaviours: confirming it is an AI when asked, ending the call on an objection, giving the configured contact route when a human is requested, declining out-of-scope requests; verify a scripted test for each, with objections and requests recorded in the outcome
- [ ] 10.5 Implement the action path on the control side: record the request, decide, execute, record the result; verify tests that an action not in the brief is denied, a denial informs the agent and the call continues, an evaluation failure denies, and a failed audit write blocks the action
- [ ] 10.6 Implement the record-answer action for questions in the brief only, with corrections and per-question status in the outcome; verify tests for an unknown question, a corrected answer, a declined question, an early hang-up, and that answer text is absent from the audit log
- [ ] 10.7 End the call on completion, on request, on hang-up and at maximum duration with a closing sentence, then assemble the outcome; verify a scripted test for each ending
- [ ] 10.8 Store the transcript of both sides as call content and keep no audio; verify a test that a transcript exists after a call and no audio exists in storage or on disk
- [ ] 10.9 Fail the call when the speech provider drops mid-call, keeping answers and transcript so far; verify a test on the simulated provider
- [ ] 10.10 Write `docs/call-types.md` on defining a call type and writing a brief, including the contact route and retention period; verify the example brief is accepted

## 11. MCP tool

- [ ] 11.1 Implement the MCP server offering submit, status and cancel as a client of the HTTP API using an agent credential; verify with an MCP client that a brief can be submitted and its outcome fetched
- [ ] 11.2 Record the interface used in the audit entry for each submission; verify a test that the same brief sent through the HTTP API, the MCP tool and the CLI gets the same decision and three entries naming the three interfaces
- [ ] 11.3 Write `docs/mcp.md` on connecting an agent; verify the documented configuration works with an MCP client

## 12. Deployment and end-to-end checks

- [ ] 12.1 Build one container image that runs as control or as voice worker, and a compose file with PostgreSQL; verify that starting it on a clean machine gives a gateway that passes the quickstart
- [ ] 12.2 Run the whole path on simulated adapters: submit, approve, call, record answers, fetch outcome, verify the audit log, erase the content, verify the audit log again; verify it passes as an automated test
- [ ] 12.3 Run the whole path through Telnyx and the chosen speech provider to a test phone; verify the disclosure is heard first and the outcome and transcript match the conversation
- [ ] 12.4 Capture outbound network traffic during 12.2 and 12.3; verify that call content reaches only the carrier and speech provider and that nothing is sent to any other party
- [ ] 12.5 Run simulated calls at a sustained 20 calls per second for ten minutes; verify audit writes keep pace and record the measured rates in `docs/load-test.md`
- [ ] 12.6 List every scenario in the nine specs against the test that covers it; verify no scenario is left without a test

## Workflow follow-up

- Have a lawyer review the GDPR and EU AI Act mapping before publishing any compliance claim.
- Archive the change once the checks in group 12 pass.
