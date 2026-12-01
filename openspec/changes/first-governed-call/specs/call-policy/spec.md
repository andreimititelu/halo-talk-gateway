# Spec Delta

## Purpose

Lets an organisation state, in rules it can read and review, which calls its agents may place and what they may do during them, and guarantees that nothing happens without a decision under those rules.

## ADDED Requirements

### Requirement: Evaluation before dialling
The system SHALL evaluate every valid brief against the active policy before any dialling, and SHALL reach exactly one of three decisions: allow, deny, or require approval.

#### Scenario: Brief allowed
- **WHEN** a brief satisfies an allow rule that requires no approval
- **THEN** the call proceeds to dialling

#### Scenario: Brief denied
- **WHEN** a brief breaks a rule
- **THEN** the call moves to state `denied` and is never dialled

#### Scenario: Brief needs approval
- **WHEN** a brief matches a rule that requires approval
- **THEN** the call moves to state `awaiting-approval` and names the group that must approve

### Requirement: Deny by default
The system SHALL deny any brief that no rule explicitly allows.

#### Scenario: Unknown call type
- **WHEN** a brief names a call type that the policy does not mention
- **THEN** the call is denied

### Requirement: Refusal when no decision is reached
The system SHALL refuse a call or action when policy evaluation fails, times out or is unavailable, and SHALL record the refusal with its cause.

#### Scenario: Evaluation fails
- **WHEN** policy evaluation cannot complete for a brief
- **THEN** the call moves to state `denied` with a reason stating that no decision could be reached
- **AND** the call is never dialled

### Requirement: Rule conditions
The system SHALL let policy rules depend on: the call type, the requesting identity and its groups, the destination number and country, the day and time in a stated time zone, the lawful basis, and the speech provider and its processing region.

#### Scenario: Outside permitted hours
- **WHEN** a rule permits a call type on weekdays from 09:00 to 18:00 and a brief for it would be dialled at 20:00
- **THEN** the call is denied

#### Scenario: Destination country not permitted
- **WHEN** a rule permits a call type only to numbers in listed countries and a brief targets a number elsewhere
- **THEN** the call is denied

#### Scenario: Requester not permitted for the call type
- **WHEN** a rule permits a call type only to requesters in a named group and a requester outside it submits a brief
- **THEN** the call is denied

### Requirement: Do-not-call list
The system SHALL deny any call to a number on the organisation's do-not-call list, whatever other rules allow.

#### Scenario: Number on the list
- **WHEN** a brief targets a number on the do-not-call list
- **THEN** the call is denied with a reason naming the do-not-call list

### Requirement: Consent for marketing calls
The system SHALL deny a brief whose call type is marked as marketing unless the brief carries a consent reference.

#### Scenario: Marketing call without consent
- **WHEN** a brief for a marketing call type carries no consent reference
- **THEN** the call is denied with a reason naming the missing consent

#### Scenario: Marketing call with consent
- **WHEN** a brief for a marketing call type carries a consent reference and satisfies every other rule
- **THEN** the missing-consent rule does not deny it

### Requirement: Re-evaluation immediately before dialling
The system SHALL evaluate a brief again immediately before each dialling attempt and SHALL NOT dial if the brief is no longer allowed.

#### Scenario: Number added to the do-not-call list during approval
- **WHEN** a number is added to the do-not-call list while a call to it awaits approval, and the call is then approved
- **THEN** the call is denied and never dialled

### Requirement: Action evaluation
The system SHALL evaluate every in-call action request against the active policy and the brief, and SHALL decide allow or deny before the action takes effect.

#### Scenario: Action permitted
- **WHEN** an action is listed in the brief and policy permits it for the call type
- **THEN** the decision is allow

#### Scenario: Action not permitted for the call type
- **WHEN** an action is listed in the brief but policy forbids it for the call type
- **THEN** the decision is deny

### Requirement: Policy versioning
The system SHALL give every change to the policy a new version, and SHALL record with each decision the policy version that produced it. A policy change SHALL NOT alter decisions already recorded.

#### Scenario: Decisions before and after a change
- **WHEN** one brief is decided, the policy is changed, and a second brief is decided
- **THEN** the two decisions record different policy versions

### Requirement: Invalid policy does not take effect
The system SHALL reject a policy that is malformed or internally inconsistent, report what is wrong, and keep the previous version active.

#### Scenario: Malformed policy submitted
- **WHEN** a policy admin submits a malformed policy
- **THEN** the system rejects it with an error describing the problem
- **AND** decisions continue under the previous version

### Requirement: Decisions are explained
The system SHALL identify, for every decision, the rule or rules that produced it, and SHALL give the requester the reason for a denial.

#### Scenario: Denial reason returned
- **WHEN** a brief is denied for being outside permitted hours
- **THEN** the outcome fetched by the requester states that reason
- **AND** the audit entry identifies the rule

### Requirement: Policy changes are restricted
The system SHALL accept policy changes only from an identity permitted to change policy.

#### Scenario: Requester tries to change policy
- **WHEN** an identity without permission to change policy submits a policy
- **THEN** the system refuses and the active policy is unchanged
