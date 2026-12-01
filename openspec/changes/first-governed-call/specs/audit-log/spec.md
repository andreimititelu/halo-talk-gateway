# Spec Delta

## Purpose

Keeps a record of every request, decision, approval, action and outcome that an auditor can trust to be complete and unaltered, without holding personal content about the people called.

## ADDED Requirements

### Requirement: Events recorded
The system SHALL record an entry for each of these events: brief submitted or rejected, policy decision, approval requested, decided or expired, dialling attempt and its result, call started and ended, action requested, decided and completed, outcome recorded, call cancelled, content erased or expired, policy changed, and an operation refused for lack of permission.

#### Scenario: A complete call
- **WHEN** a call is submitted, approved, placed and completed
- **THEN** the log holds entries for the submission, the policy decision, the approval, the dialling attempt, the start and end of the call, each action and the outcome

#### Scenario: A refused operation
- **WHEN** an identity attempts an operation it has no permission for
- **THEN** the log holds an entry for the refusal

### Requirement: Entry content
The system SHALL record in every entry the time, the acting identity, the type of event, the call ID where one applies, the decision or result, the policy version where a decision was made, and a fingerprint of any call content the event concerns.

#### Scenario: Policy decision entry
- **WHEN** a policy decision is recorded
- **THEN** the entry contains the time, the call ID, the decision, the rule that produced it and the policy version

### Requirement: No personal content about the person called
The system SHALL NOT store in the audit log the phone number, name or other identity of the person called, the instructions or questions of a brief, the transcript, or any answer.

#### Scenario: Log inspected after a call
- **WHEN** an auditor reads every entry for a completed call
- **THEN** none contains the phone number, the name of the person called, any transcript text or any answer

### Requirement: Fingerprints do not reveal content
The system SHALL ensure that a content fingerprint in the audit log cannot be used to recover the content, or to confirm a guess at it, once that content has been erased.

#### Scenario: Guessing a phone number after erasure
- **WHEN** a call's content has been erased and someone holding the audit log tests a candidate phone number against the entry's fingerprint
- **THEN** the test cannot confirm whether the candidate is correct

### Requirement: Append-only
The system SHALL offer no operation that changes or removes an audit entry.

#### Scenario: Operator tries to delete an entry
- **WHEN** any identity, including an operator, looks for a way to edit or delete an entry
- **THEN** no interface provides one

### Requirement: Tampering is detectable
The system SHALL provide a verification that detects any entry that has been altered, removed, inserted or reordered outside the gateway, and identifies where the log first fails.

#### Scenario: Untouched log
- **WHEN** an auditor verifies a log that has not been tampered with
- **THEN** verification succeeds

#### Scenario: Entry altered in storage
- **WHEN** an entry is changed directly in storage and an auditor runs verification
- **THEN** verification fails and identifies the first affected entry

#### Scenario: Entry removed from storage
- **WHEN** an entry is deleted directly from storage and an auditor runs verification
- **THEN** verification fails

### Requirement: Nothing proceeds unrecorded
The system SHALL NOT carry out a step whose audit entry cannot be written.

#### Scenario: Log unavailable before dialling
- **WHEN** the audit log cannot be written when a call is due to be dialled
- **THEN** the call is not dialled and moves to state `failed`

#### Scenario: Log unavailable for an action
- **WHEN** the audit log cannot be written when an action is requested
- **THEN** the action does not take effect

### Requirement: Read access is restricted
The system SHALL let only identities with audit permission read the audit log.

#### Scenario: Auditor reads the log
- **WHEN** an identity with audit permission queries entries for a call ID or a period
- **THEN** the system returns the matching entries

#### Scenario: Other identity reads the log
- **WHEN** an identity without audit permission queries the log
- **THEN** the system refuses

### Requirement: The log survives erasure of content
The system SHALL keep every audit entry when the content of a call is erased or expires, and verification SHALL still succeed afterwards.

#### Scenario: Verification after erasure
- **WHEN** the content of a call is erased and an auditor then verifies the log
- **THEN** every entry for that call is still present and verification succeeds

### Requirement: Export for independent verification
The system SHALL let an auditor export the entries for a period, together with what is needed to verify their integrity without access to the gateway.

#### Scenario: Export handed to an external auditor
- **WHEN** an auditor exports a period of the log and verifies the export on a separate machine
- **THEN** verification succeeds for an untampered export and fails for an altered one

### Requirement: Audit retention period
The system SHALL keep audit entries for the audit retention period configured by the organisation, independently of how long call content is kept.

#### Scenario: Content expired, audit period not
- **WHEN** a call's content has passed its retention period but the audit retention period has not
- **THEN** the content is gone and the audit entries remain
