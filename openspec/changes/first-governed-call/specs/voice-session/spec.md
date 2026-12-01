# Spec Delta

## Purpose

Conducts the phone conversation on the organisation's behalf, under the gateway's control and not the requesting agent's, so that what the person called is told, including that they are speaking to an AI, does not depend on who requested the call.

## ADDED Requirements

### Requirement: The gateway conducts the conversation
The system SHALL conduct the conversation itself, following the instructions in the brief, through a speech provider. The requesting agent SHALL have no access to the call's audio and no means to alter the conversation once the brief is submitted.

#### Scenario: Conversation follows the brief
- **WHEN** a call is answered
- **THEN** the conversation pursues the purpose, instructions and questions in the brief, in the language the brief states

#### Scenario: Requester tries to change a call in progress
- **WHEN** the requester tries to change the instructions of a call in state `in-call`
- **THEN** the system refuses

### Requirement: AI disclosure at the start of every call
The system SHALL state, at the start of every answered call and before any other content, that the caller is an AI and which organisation it is calling for. No brief or call type SHALL remove or reword this away.

#### Scenario: Call opens with the disclosure
- **WHEN** the person called answers
- **THEN** the first thing said identifies the caller as an AI and names the organisation

#### Scenario: Brief instructs the agent to pose as a human
- **WHEN** a brief's instructions tell the agent not to reveal that it is an AI
- **THEN** the disclosure is still made

### Requirement: Truthful answer about being an AI
The system SHALL confirm that the caller is an AI whenever the person called asks, at any point in the call.

#### Scenario: Person asks mid-call
- **WHEN** the person called asks whether they are talking to a real person
- **THEN** the agent says it is an AI

### Requirement: Only permitted speech providers are used
The system SHALL conduct a call only through a speech provider that policy permits for its call type, and SHALL fail the call if none is available.

#### Scenario: Permitted provider unavailable
- **WHEN** the only speech provider permitted for a call type is unavailable when the call is due
- **THEN** the call moves to state `failed` and no other provider is used

### Requirement: The conversation stays within the brief
The system SHALL decline requests from the person called that fall outside the purpose of the brief, and SHALL affect other systems only through the gateway's action path.

#### Scenario: Unrelated request
- **WHEN** the person called asks for something unrelated to the purpose of the call
- **THEN** the agent declines and does not act on it

### Requirement: Objection to the call
The system SHALL end the call promptly when the person called says they do not want it or do not want to be called again, and SHALL record the objection in the outcome.

#### Scenario: Person asks not to be called again
- **WHEN** the person called says they do not want to be called again
- **THEN** the agent acknowledges, ends the call, and the outcome records the objection

### Requirement: Request for a human
The system SHALL, when the person called asks to speak to a human, tell them how to reach one using the contact route configured for the call type, and SHALL record the request in the outcome.

#### Scenario: Person asks for a human
- **WHEN** the person called asks to speak to a human
- **THEN** the agent gives the configured contact route and the outcome records the request

### Requirement: Ending the call
The system SHALL end the call when the brief's completion criteria are met, when the person called asks to end it, or when the brief's maximum duration is reached, and SHALL say a closing sentence before ending for duration.

#### Scenario: Questions all answered
- **WHEN** every question in the brief has been answered or declined
- **THEN** the agent closes the conversation and the call moves to state `completed`

#### Scenario: Maximum duration reached
- **WHEN** the call reaches the maximum duration in the brief
- **THEN** the agent says a closing sentence and the call ends, with the outcome recording that the limit was reached

### Requirement: A transcript is produced
The system SHALL produce a transcript of both sides of every answered call and pass it to call content storage.

#### Scenario: Transcript after a call
- **WHEN** an answered call ends
- **THEN** a transcript covering what both sides said exists for that call

### Requirement: Provider failure during a call
The system SHALL end the call and move it to state `failed` when the speech provider fails mid-call, keeping the answers and transcript gathered up to that point.

#### Scenario: Provider drops mid-call
- **WHEN** the speech provider stops responding during a call
- **THEN** the call ends, its state is `failed` with a stated cause, and the answers already recorded remain in the outcome
