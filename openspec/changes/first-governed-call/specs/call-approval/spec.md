# Spec Delta

## Purpose

Puts a named human in front of a call before it is placed, when policy requires it, and makes sure that the person deciding is entitled to decide and has what they need to judge the call.

## ADDED Requirements

### Requirement: Approval request
The system SHALL, when policy requires approval for a brief, hold the call in state `awaiting-approval` and notify the notification destination configured for the approving group.

#### Scenario: Group notified
- **WHEN** policy requires approval from group `collections-leads` for a brief
- **THEN** the call is in state `awaiting-approval`
- **AND** a notification is sent to the destination configured for `collections-leads`

#### Scenario: Group has no destination
- **WHEN** policy names an approving group that has no notification destination
- **THEN** the call is denied with a reason stating that approval cannot be requested

### Requirement: Notifications carry no personal content
The system SHALL limit an approval notification to the call ID, the call type, the approving group and how to reach the request. It SHALL NOT include the number, the identity of the person called, the instructions or the questions.

#### Scenario: Notification content
- **WHEN** an approval notification is sent
- **THEN** it contains the call ID and call type
- **AND** it contains neither the phone number nor the name of the person called

### Requirement: Approver sees the brief and the rule
The system SHALL show a signed-in approver the full brief and the policy rule that triggered approval before they decide.

#### Scenario: Approver opens a request
- **WHEN** a member of the approving group opens a pending request
- **THEN** the system shows every field of the brief and identifies the rule that required approval

### Requirement: Pending requests can be listed
The system SHALL let an approver list the pending requests routed to groups they belong to, and SHALL NOT show them requests routed to other groups.

#### Scenario: Approver in one group
- **WHEN** an approver who belongs only to `collections-leads` lists pending requests
- **THEN** the list contains requests for `collections-leads` and none for other groups

### Requirement: Only a member of the approving group decides
The system SHALL accept a decision only from an identity that holds approval permission and belongs to the approving group at the time of the decision.

#### Scenario: Member approves
- **WHEN** a member of the approving group approves a pending request
- **THEN** the decision is accepted

#### Scenario: Non-member tries to approve
- **WHEN** an approver who does not belong to the approving group tries to decide
- **THEN** the system refuses, the request stays pending, and the attempt is recorded

### Requirement: No self-approval
The system SHALL refuse a decision from the identity that submitted the brief and from the person responsible for the agent that submitted it.

#### Scenario: Responsible person tries to approve
- **WHEN** the person responsible for the requesting agent tries to approve its brief
- **THEN** the system refuses and the request stays pending

### Requirement: Approval lets the call proceed
The system SHALL move an approved call on to dialling, subject to policy re-evaluation immediately before dialling.

#### Scenario: Call approved
- **WHEN** an entitled approver approves a pending request and the brief is still allowed
- **THEN** the call moves to state `dialling`

### Requirement: Rejection stops the call
The system SHALL require a reason for a rejection, move the call to state `rejected`, and never dial it.

#### Scenario: Call rejected
- **WHEN** an entitled approver rejects a pending request with a reason
- **THEN** the call moves to state `rejected` and the requester can fetch the reason

#### Scenario: Rejection without a reason
- **WHEN** an approver tries to reject without giving a reason
- **THEN** the system refuses the rejection and the request stays pending

### Requirement: Unanswered requests expire
The system SHALL move a call to state `expired` when its approval request has gone undecided for the period set by policy, and SHALL never dial it.

#### Scenario: Nobody decides in time
- **WHEN** an approval request reaches its expiry period with no decision
- **THEN** the call moves to state `expired`
- **AND** a later attempt to approve it is refused

### Requirement: The first decision is final
The system SHALL treat the first accepted decision on a request as final and refuse any later decision on it.

#### Scenario: Second approver decides after the first
- **WHEN** one approver rejects a request and another then tries to approve it
- **THEN** the system refuses the second decision and the call stays `rejected`

### Requirement: Decisions are recorded
The system SHALL record every accepted decision with the approver's identity, the decision, the reason given and the time.

#### Scenario: Approval recorded
- **WHEN** an approver approves a request
- **THEN** the audit log contains an entry with that approver's identity, the decision and the time
