# Spec Delta

## Purpose

Establishes who is acting on the gateway, whether a person or an agent, and limits each identity to what its role permits, so that every request, approval and change can be attributed and justified.

## ADDED Requirements

### Requirement: Every request is authenticated
The system SHALL refuse any request that does not come from an authenticated identity, on every interface.

#### Scenario: Unauthenticated submission
- **WHEN** a brief is submitted with no credentials
- **THEN** the system refuses it and issues no call ID

### Requirement: Single sign-on for people
The system SHALL let people sign in through the organisation's identity provider using OpenID Connect, on every interface a person uses, including the command-line tool.

#### Scenario: Sign-in through the identity provider
- **WHEN** a person completes sign-in at the configured identity provider
- **THEN** the system recognises them under the identity the provider asserts

#### Scenario: Sign-in from the command line
- **WHEN** a person signs in from the command-line tool
- **THEN** they authenticate at the identity provider and the tool acts under their identity afterwards

### Requirement: Groups are read at sign-in
The system SHALL take a person's group membership from the result of each sign-in and SHALL NOT carry membership over from an earlier session.

#### Scenario: Person added to a group
- **WHEN** a person is added to a group in the directory and then signs in
- **THEN** the system treats them as a member of that group

#### Scenario: Person removed from a group
- **WHEN** a person is removed from a group in the directory and then signs in again
- **THEN** the system no longer treats them as a member of that group

### Requirement: Sessions expire
The system SHALL end a person's session after a configurable period, after which they must sign in again.

#### Scenario: Session past its lifetime
- **WHEN** a person acts with a session older than the configured period
- **THEN** the system refuses the request until they sign in again

### Requirement: File-based identities
The system SHALL support users, credentials and groups defined in the gateway's configuration as an identity source that works without an identity provider.

#### Scenario: Gateway with no identity provider
- **WHEN** the gateway is configured with file-based users and groups and no identity provider
- **THEN** those users can authenticate and hold the groups the file gives them

### Requirement: Agent identities
The system SHALL give each agent its own identity and credential, separate from any person's sign-in, and SHALL record a responsible person for every agent.

#### Scenario: Agent authenticates
- **WHEN** an agent presents its credential
- **THEN** the system recognises it under its own identity, not that of its responsible person

#### Scenario: Agent without a responsible person
- **WHEN** an operator tries to create an agent identity without naming a responsible person
- **THEN** the system refuses to create it

### Requirement: Agent credentials can be revoked
The system SHALL let an operator revoke an agent's credential, and SHALL refuse every later request made with it.

#### Scenario: Revoked credential used
- **WHEN** an agent submits a brief with a revoked credential
- **THEN** the system refuses the request

### Requirement: Roles are bundles of permissions
The system SHALL provide the roles requester, approver, policy admin, auditor, privacy officer and operator, each a named set of permissions, and SHALL let an organisation rename them and define its own.

#### Scenario: Organisation defines a role
- **WHEN** an operator defines a role combining auditor and privacy officer permissions
- **THEN** an identity given that role has exactly those permissions

### Requirement: Roles are assigned through groups
The system SHALL assign roles to people according to a configurable mapping from groups to roles.

#### Scenario: Group mapped to a role
- **WHEN** group `compliance` is mapped to the auditor role and a member of `compliance` signs in
- **THEN** that person has auditor permissions

### Requirement: Permissions are enforced
The system SHALL refuse any operation the acting identity's roles do not permit, and SHALL record the refusal.

#### Scenario: Auditor submits a brief
- **WHEN** an identity holding only the auditor role submits a brief
- **THEN** the system refuses it

#### Scenario: Requester reads the audit log
- **WHEN** an identity holding only the requester role tries to read the audit log
- **THEN** the system refuses it

#### Scenario: Refusal recorded
- **WHEN** an operation is refused for lack of permission
- **THEN** the audit log contains an entry naming the identity and the operation attempted

### Requirement: No role means no access
The system SHALL grant an authenticated identity that holds no role no permission at all.

#### Scenario: Signed in without a mapped group
- **WHEN** a person signs in and belongs to no group mapped to a role
- **THEN** every operation they attempt is refused
