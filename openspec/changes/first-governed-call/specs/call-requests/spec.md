# Spec Delta

## Purpose

Lets agents ask the gateway to place a phone call by submitting a call brief, and lets them follow that call from request to recorded outcome without ever dialling themselves.

## ADDED Requirements

### Requirement: Call brief submission
The system SHALL accept a call brief containing: the number and identity of the person called, a call type, the language of the call, instructions, the questions to ask, a lawful basis with a consent reference where one applies, the actions the call may use, what counts as done, and limits (maximum duration, retry limit, calling window).

#### Scenario: Valid brief accepted
- **WHEN** an authenticated requester submits a brief containing every required field
- **THEN** the system returns a call ID and the call is in state `requested`

### Requirement: Brief validation
The system SHALL reject a brief that is incomplete or malformed, name every missing or invalid field in the response, and place no call for it.

#### Scenario: Missing lawful basis
- **WHEN** a requester submits a brief with no lawful basis
- **THEN** the system rejects the brief with an error naming the lawful basis field
- **AND** no call ID is issued

#### Scenario: Several fields invalid
- **WHEN** a requester submits a brief with a malformed phone number and no call type
- **THEN** the error names both fields

### Requirement: Requester identity is bound to the brief
The system SHALL attribute every brief to the authenticated identity that submitted it and SHALL ignore or reject any attempt in the brief to claim a different requester.

#### Scenario: Brief claims another requester
- **WHEN** agent A submits a brief stating that agent B is the requester
- **THEN** the system rejects the brief or records agent A as the requester
- **AND** agent B is never recorded as the requester

### Requirement: Asynchronous submission
The system SHALL respond to a submission with a call ID without waiting for policy approval by a human or for the call to take place.

#### Scenario: Brief that needs approval
- **WHEN** a requester submits a brief that policy routes to human approval
- **THEN** the submission returns a call ID immediately
- **AND** the call is in state `awaiting-approval`

### Requirement: Call lifecycle states
The system SHALL hold every call in exactly one of these states: `requested`, `awaiting-approval`, `dialling`, `in-call`, `completed`, `denied`, `rejected`, `expired`, `cancelled`, `failed`. The last six are final, and a call in a final state SHALL NOT change state again.

#### Scenario: Call allowed without approval
- **WHEN** policy allows a brief with no approval required
- **THEN** the call moves from `requested` to `dialling`, then `in-call` once answered, then `completed`

#### Scenario: Final state does not change
- **WHEN** a call is in state `denied`
- **THEN** no request, approval or policy change moves it to another state

### Requirement: Outcome retrieval
The system SHALL let a requester fetch the current state of a call they submitted and, once the call is in a final state, its outcome: the result, the answers collected, and the reason for any refusal or failure.

#### Scenario: Completed call
- **WHEN** a requester fetches a call they submitted that is in state `completed`
- **THEN** the system returns the state, the answers collected and which questions went unanswered

#### Scenario: Denied call
- **WHEN** a requester fetches a call they submitted that was denied by policy
- **THEN** the system returns state `denied` and the reason for the denial

#### Scenario: Another requester's call
- **WHEN** a requester fetches a call submitted by a different requester
- **THEN** the system refuses the request

### Requirement: Outcome callback
The system SHALL notify the callback address supplied in a brief when the call reaches a final state. A failed callback delivery SHALL NOT change the call's state or outcome.

#### Scenario: Callback delivered
- **WHEN** a call with a callback address reaches state `completed`
- **THEN** the system sends a notification carrying the call ID and final state to that address

#### Scenario: Callback address unreachable
- **WHEN** the callback address cannot be reached
- **THEN** the call's state and outcome are unchanged and remain fetchable

### Requirement: Cancellation before dialling
The system SHALL let the requester cancel a call that has not yet started dialling, and SHALL refuse cancellation once dialling has begun.

#### Scenario: Cancel while awaiting approval
- **WHEN** the requester cancels a call in state `awaiting-approval`
- **THEN** the call moves to state `cancelled` and is never dialled

#### Scenario: Cancel during the call
- **WHEN** the requester tries to cancel a call in state `in-call`
- **THEN** the system refuses the cancellation

### Requirement: Calling window
The system SHALL NOT begin dialling outside the calling window stated in the brief, and SHALL move a call to `expired` if its window closes before dialling begins.

#### Scenario: Window closes during approval
- **WHEN** a call is still awaiting approval when its calling window closes
- **THEN** the call moves to state `expired` and is never dialled

### Requirement: Equivalent interfaces
The system SHALL offer brief submission, cancellation and outcome retrieval through an HTTP API, an MCP tool and a command-line tool, and SHALL apply the same validation, policy, approval and audit to a brief whichever interface it arrives through.

#### Scenario: Same brief through each interface
- **WHEN** the same brief is submitted once through each of the three interfaces by the same requester
- **THEN** each submission receives the same policy decision

#### Scenario: Interface recorded
- **WHEN** a brief is submitted through the MCP tool
- **THEN** the audit entry for the submission records that interface
