# Spec Delta

## Purpose

Holds the personal content of each call, apart from the audit log, for only as long as the organisation has set, and lets the organisation hand that content to the person it concerns or erase it on request.

## ADDED Requirements

### Requirement: Personal content is held apart from the audit log
The system SHALL store the phone number and identity of the person called, the brief's instructions and questions, the transcript and the answers as call content, separately from the audit log and linked to it only by call ID and fingerprint.

#### Scenario: Content after a completed call
- **WHEN** a call completes
- **THEN** its number, identity, brief, transcript and answers are held as call content
- **AND** none of them is held in the audit log

### Requirement: Transcript and outcome kept, audio not
The system SHALL keep the transcript and the structured outcome of a call, and SHALL NOT keep any audio of the call after it ends.

#### Scenario: Audio after a call
- **WHEN** a call has ended
- **THEN** no audio of it can be retrieved through any interface or found in storage

### Requirement: Retention period per call type
The system SHALL delete a call's content when the retention period for its call type has passed, applying the organisation's default period to a call type that sets none, and SHALL record the deletion.

#### Scenario: Retention period passes
- **WHEN** a call's content reaches the end of its call type's retention period
- **THEN** the content is deleted and the audit log records that it expired

#### Scenario: Call type without its own period
- **WHEN** a call type sets no retention period
- **THEN** the organisation's default period applies to its calls

### Requirement: Erasure on request
The system SHALL let an identity with privacy permission erase all call content held about a person, across every call to them, and SHALL record the erasure without recording who the person was.

#### Scenario: Person asks for erasure
- **WHEN** a privacy officer erases the content held about a person who was called three times
- **THEN** the content of all three calls is deleted
- **AND** the audit log records three erasures by call ID without the person's number or name

#### Scenario: Identity without privacy permission
- **WHEN** an identity without privacy permission tries to erase content
- **THEN** the system refuses

### Requirement: Erased content cannot be recovered
The system SHALL make erased or expired content unretrievable through every interface.

#### Scenario: Requester fetches an erased call
- **WHEN** the requester fetches the outcome of a call whose content has been erased
- **THEN** the system returns the call's state and that its content was erased, with no answers or transcript

### Requirement: Access request
The system SHALL let an identity with privacy permission retrieve everything held about a person, across every call to them, in a form that can be handed to that person.

#### Scenario: Person asks what is held about them
- **WHEN** a privacy officer looks up a person by phone number
- **THEN** the system returns the content of every call to that number, including transcripts and answers

### Requirement: Access to content is limited
The system SHALL show call content only to the requester of that call, to an approver deciding on it while it is pending for their group, and to identities with privacy permission. Audit permission alone SHALL NOT give access to call content.

#### Scenario: Auditor asks for a transcript
- **WHEN** an identity holding only audit permission asks for the transcript of a call
- **THEN** the system refuses

#### Scenario: Approver after the decision
- **WHEN** an approver tries to open the brief of a call they decided on earlier
- **THEN** the system refuses

### Requirement: Content can be checked against the audit log
The system SHALL let call content that still exists be verified against the fingerprint recorded for it in the audit log.

#### Scenario: Transcript unchanged
- **WHEN** a stored transcript is verified against its audit fingerprint
- **THEN** verification succeeds

#### Scenario: Transcript altered in storage
- **WHEN** a transcript is changed directly in storage and then verified
- **THEN** verification fails

### Requirement: Content stays within the deployment
The system SHALL send call content only to the carrier and speech provider used for that call, and SHALL send no call content or usage data to the halo:talk project or any other party.

#### Scenario: Call completed
- **WHEN** a call runs from submission to outcome
- **THEN** the only external parties that received any of its content are the configured carrier and the permitted speech provider

### Requirement: Callback carries no call content
The system SHALL limit an outcome callback to the call ID and final state, so that answers and transcripts are obtained only by an authenticated fetch.

#### Scenario: Callback for a completed call
- **WHEN** the system notifies a callback address that a call completed
- **THEN** the notification contains the call ID and state and no answers, transcript or phone number
