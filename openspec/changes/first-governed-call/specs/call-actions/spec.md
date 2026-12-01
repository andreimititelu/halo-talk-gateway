# Spec Delta

## Purpose

Provides the one route by which an agent can do anything during a call beyond speaking, so that every action is checked against policy before it takes effect and recorded whether or not it was allowed.

## ADDED Requirements

### Requirement: One path for every action
The system SHALL handle every in-call action in the same order: the request is recorded, policy decides, an allowed action is executed, and the result is recorded. No action SHALL take effect before policy has allowed it.

#### Scenario: Allowed action
- **WHEN** the agent requests an action that policy allows
- **THEN** the action takes effect only after the decision
- **AND** the audit log holds the request, the decision and the result, in that order

### Requirement: Only actions listed in the brief
The system SHALL deny any action that the call's brief does not list as permitted.

#### Scenario: Action missing from the brief
- **WHEN** the agent requests an action the brief does not list
- **THEN** the action is denied and has no effect

### Requirement: Denied actions do not end the call
The system SHALL tell the agent when an action is denied, let the conversation continue, and record the denial.

#### Scenario: Action denied mid-call
- **WHEN** an action is denied during a call
- **THEN** the agent is informed, the call continues, and the audit log records the denial

### Requirement: Actions are refused when no decision is reached
The system SHALL deny an action when policy evaluation for it fails, times out or is unavailable.

#### Scenario: Evaluation unavailable mid-call
- **WHEN** policy evaluation cannot complete for an action request
- **THEN** the action is denied and has no effect

### Requirement: Recording an answer
The system SHALL provide an action that records the answer given by the person called to a question in the brief, and SHALL refuse to record an answer to a question the brief does not contain.

#### Scenario: Answer to a question in the brief
- **WHEN** the agent records an answer to a question listed in the brief
- **THEN** the answer is stored with the call and appears in the outcome

#### Scenario: Answer to a question not in the brief
- **WHEN** the agent tries to record an answer to a question the brief does not contain
- **THEN** the action is refused and nothing is stored

#### Scenario: Answer corrected during the call
- **WHEN** the person called corrects an earlier answer and the agent records the new one
- **THEN** the outcome shows the latest answer and the audit log records both actions

### Requirement: Question status in the outcome
The system SHALL report, for every question in the brief, whether it was answered, declined by the person called, or not reached.

#### Scenario: Call ends early
- **WHEN** a call ends after two of five questions have been answered
- **THEN** the outcome shows two questions as answered and three as not reached

#### Scenario: Person declines a question
- **WHEN** the person called refuses to answer a question
- **THEN** the outcome shows that question as declined

### Requirement: Action records keep personal content out of the audit log
The system SHALL record each action in the audit log with the action name, the decision, the policy version and the result, and SHALL keep the content of answers out of the audit log.

#### Scenario: Answer recorded
- **WHEN** an answer is recorded
- **THEN** the audit entry names the action and the question concerned
- **AND** the text of the answer does not appear in the audit log

### Requirement: Failed actions are reported
The system SHALL tell the agent when an allowed action fails to execute, and SHALL record the failure.

#### Scenario: Answer cannot be stored
- **WHEN** an allowed action fails while executing
- **THEN** the agent is informed of the failure and the audit log records it
