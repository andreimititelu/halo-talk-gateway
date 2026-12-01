# Spec Delta

## Purpose

Places outbound phone calls through the organisation's own carrier, with the gateway as the only holder of the means to dial, so that no call can be made around the gateway's checks.

## ADDED Requirements

### Requirement: Calls go through the organisation's carrier
The system SHALL place outbound calls through a carrier connection configured by an operator, using the organisation's own carrier account.

#### Scenario: Call placed
- **WHEN** an authorised call reaches state `dialling`
- **THEN** the system dials the number in the brief through the configured carrier connection

### Requirement: Carrier credentials stay inside the gateway
The system SHALL NOT disclose carrier credentials through any interface, outcome, notification or log.

#### Scenario: Operator reads the carrier configuration
- **WHEN** an operator views the carrier configuration
- **THEN** the credentials are not shown

#### Scenario: Requester has no access to credentials
- **WHEN** a requester uses any operation available to them
- **THEN** no response contains carrier credentials

### Requirement: No dialling without authorisation
The system SHALL dial only for a call that policy has allowed and, where policy required it, an approver has approved. It SHALL offer no operation that dials outside this path.

#### Scenario: Denied call
- **WHEN** a call is in state `denied`
- **THEN** the system never dials it

#### Scenario: Call awaiting approval
- **WHEN** a call is in state `awaiting-approval`
- **THEN** the system does not dial it

### Requirement: Caller number is set by the organisation
The system SHALL present the caller number configured by an operator for the organisation or the call type, and SHALL NOT let a brief choose a different caller number.

#### Scenario: Brief supplies a caller number
- **WHEN** a brief tries to set the number the call appears to come from
- **THEN** the system rejects the brief or ignores the field, and presents the configured number

### Requirement: Dialling results are reported
The system SHALL distinguish and report these results of a dialling attempt: answered, answering machine, no answer, busy, declined, invalid number and carrier failure.

#### Scenario: Call answered
- **WHEN** the person called answers
- **THEN** the call moves to state `in-call`

#### Scenario: Invalid number
- **WHEN** the carrier reports that the number does not exist
- **THEN** the call moves to state `failed` with the result invalid number and is not retried

### Requirement: Answering machines
The system SHALL hang up without leaving a message when an answering machine or voicemail answers, record the result as answering machine, and count the attempt against the brief's retry limit.

#### Scenario: Voicemail answers
- **WHEN** a voicemail service answers the call
- **THEN** the system hangs up without speaking and records the attempt with the result answering machine

#### Scenario: Voicemail on the last attempt
- **WHEN** an answering machine answers the last permitted attempt
- **THEN** the call moves to state `failed` with the result answering machine

### Requirement: Retries stay within the brief's limits
The system SHALL redial after a no-answer, busy or answering-machine result only up to the retry limit in the brief, only inside the brief's calling window, and SHALL record every attempt.

#### Scenario: No answer with retries left
- **WHEN** a call is not answered and the brief allows a further attempt inside its calling window
- **THEN** the system dials again and records both attempts

#### Scenario: Retry limit reached
- **WHEN** the last permitted attempt is not answered
- **THEN** the call moves to state `failed` with the result no answer

#### Scenario: Person declines the call
- **WHEN** the person called actively declines the call
- **THEN** the system does not redial and the call moves to state `failed` with the result declined

### Requirement: Carrier failure is surfaced
The system SHALL move a call to state `failed` with a stated cause when the carrier connection is unavailable or fails, and SHALL NOT leave the call without a final state.

#### Scenario: Carrier unreachable
- **WHEN** the carrier connection cannot be reached when a call is due to be dialled
- **THEN** the call moves to state `failed` with the result carrier failure

### Requirement: The call ends when either side hangs up
The system SHALL end the call and release the line when the person called hangs up or when the voice session ends the call.

#### Scenario: Person hangs up
- **WHEN** the person called hangs up during the conversation
- **THEN** the call leaves state `in-call` and reaches a final state with the outcome recorded so far
