# DevInsight AI Lite — Week 02: Requirements and System Design

## 1. Software Requirements Specification (SRS)

### Purpose and scope

DevInsight AI Lite is a proposed browser-based issue tracking system. It
allows reporters to submit issues, developers to review and resolve
them, and administrators to assign and monitor work. It extends the Week
01 Python validation, search, sorting and summary utility. This document
is a design proposal, not an implementation report.

### Actors

- Reporter: submits and tracks issues.
- Developer: reviews and updates assigned issues.
- Administrator: manages assignments and monitors activity.

### Assumptions

Authentication is required. Issue IDs are unique positive integers. AI
suggestions require administrator approval. A Python REST backend and
relational database are proposed choices.

### Functional requirements

| ID    | Requirement                                        |
|-------|----------------------------------------------------|
| FR-01 | Authenticate users with valid credentials.         |
| FR-02 | Allow authenticated users to submit issues.        |
| FR-03 | Validate input and reject invalid records.         |
| FR-04 | Generate unique issue IDs.                         |
| FR-05 | Display issue details.                             |
| FR-06 | Search by ID or title.                             |
| FR-07 | Filter by priority and status.                     |
| FR-08 | Sort by priority.                                  |
| FR-09 | Allow authorized status updates.                   |
| FR-10 | Allow administrators to assign developers.         |
| FR-11 | Display issue counts and statistics.               |
| FR-12 | Display useful error messages.                     |
| FR-13 | Record status changes.                             |
| FR-14 | Optionally suggest priorities using AI for review. |

Validation: title 1–150 characters; description required, maximum 2000
characters; priority Low/Medium/High; status Open/In
Progress/Resolved/Closed; reporter must exist; assignee is optional and
must be a developer.

### Nonfunctional requirements

| ID     | Category        | Requirement                                                                     |
|--------|-----------------|---------------------------------------------------------------------------------|
| NFR-01 | Performance     | Search returns within 2 seconds for 1,000 records under normal test conditions. |
| NFR-02 | Security        | Store securely hashed passwords.                                                |
| NFR-03 | Access control  | Enforce role permissions.                                                       |
| NFR-04 | Usability       | Submit an issue in at most five form steps.                                     |
| NFR-05 | Reliability     | Invalid input does not terminate the application.                               |
| NFR-06 | Maintainability | Separate backend functionality into modules.                                    |
| NFR-07 | Compatibility   | Support current Chrome and Edge browsers.                                       |
| NFR-08 | Scalability     | Support at least 10,000 issue records.                                          |
| NFR-09 | Integrity       | Enforce unique IDs and valid relationships.                                     |
| NFR-10 | Testability     | Map requirements to acceptance tests.                                           |

Performance and capacity figures are proposed targets, not measured
results.

## 2. User stories and acceptance criteria

| ID    | User story                                                                     | Acceptance criteria                                                                                                 |
|-------|--------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------|
| US-01 | As a reporter, I want to submit issues so the team can investigate them.       | Valid input creates an Open issue with a unique ID; an empty title is rejected without saving.                      |
| US-02 | As a developer, I want to search by ID or title so I can find issues.          | Existing ID returns the issue; unknown ID returns no results.                                                       |
| US-03 | As a developer, I want filtering and sorting so I can prioritize work.         | High filter returns only High issues; descending sort shows High first.                                             |
| US-04 | As an administrator, I want to assign developers so responsibility is clear.   | Valid developer is assigned; unauthorized assignment is rejected.                                                   |
| US-05 | As a developer, I want to update assigned issue status so progress is visible. | Open to In Progress is saved; resolution creates a history record.                                                  |
| US-06 | As an administrator, I want statistics so I can monitor progress.              | Total and per-status counts are shown and status counts sum to the total.                                           |
| US-07 | As an administrator, I want AI priority suggestions so I can review issues.    | Suggestions are displayed when available; failure does not block issue access; no automatic priority change occurs. |

## 3. Prioritized backlog

| ID    | Work item                       | Priority       | Story |
|-------|---------------------------------|----------------|-------|
| PB-01 | Login and access control        | Must           | —     |
| PB-02 | Issue submission and validation | Must           | US-01 |
| PB-03 | Database storage                | Must           | US-01 |
| PB-04 | Search                          | Must           | US-02 |
| PB-05 | Assignment                      | Must           | US-04 |
| PB-06 | Status updates                  | Must           | US-05 |
| PB-07 | Issue details                   | Must           | US-02 |
| PB-08 | Filtering and sorting           | Should         | US-03 |
| PB-09 | History                         | Should         | US-05 |
| PB-10 | Dashboard                       | Should         | US-06 |
| PB-11 | AI suggestions                  | Could          | US-07 |
| PB-12 | Automatic resolution            | Won’t have yet | —     |

Suggested board columns: Backlog, To Do, In Progress, Done. Suggested
first workflow: submit, store, assign, update, resolve. Actual GitHub
issues and project link must be added after creation.

## 4. Use-case view

``` mermaid
flowchart LR
 R[Reporter] --- A((Submit issue))
 R --- B((Search / view issues))
 D[Developer] --- B
 D --- C((Filter / sort issues))
 D --- E((Update status))
 M[Administrator] --- B
 M --- F((Assign issue))
 M --- G((View summary))
```

Main flow: authenticated reporter enters data, system validates, saves
and returns a unique ID. Invalid input produces an error and no record
is saved.

## 5. ERD

``` mermaid
erDiagram
 USER ||--o{ ISSUE : reports
 USER o|--o{ ISSUE : assigned
 ISSUE ||--o{ ISSUE_HISTORY : has
 USER ||--o{ ISSUE_HISTORY : changes
 USER {
   int user_id PK
   string name
   string email UK
   string password_hash
   string role
 }
 ISSUE {
   int issue_id PK
   string title
   string description
   string priority
   string status
   int reporter_id FK
   int assignee_id FK
   datetime created_at
 }
 ISSUE_HISTORY {
   int history_id PK
   int issue_id FK
   int changed_by FK
   string old_status
   string new_status
   datetime changed_at
 }
```

Each issue has one reporter, zero or one assignee, and zero or more
history records. Backend validates assignee role.

## 6. System architecture

``` mermaid
flowchart TB
 U[Reporter / Developer / Administrator] --> B[Web Browser]
 B <-->|Interaction| F[Frontend]
 F <-->|HTTPS / JSON| API[Python REST API and Business Logic]
 API <-->|SQL| DB[(Relational Database)]
 API -.->|Optional API request| AI[AI Priority Suggestion Service]
```

Frontend collects input; backend authenticates, validates and processes;
database persists records; optional AI returns suggestions. Example
request: POST /api/issues with title, description and priority. Valid
input returns created issue ID and Open status; invalid input returns
HTTP 400.

## 7. Traceability matrix

| Requirements          | Feature            | Story | Backlog      |
|-----------------------|--------------------|-------|--------------|
| FR-01, NFR-02, NFR-03 | Authentication     | —     | PB-01        |
| FR-02–04              | Creation           | US-01 | PB-02, PB-03 |
| FR-05–06              | Search and view    | US-02 | PB-04, PB-07 |
| FR-07–08              | Filter and sort    | US-03 | PB-08        |
| FR-10                 | Assignment         | US-04 | PB-05        |
| FR-09, FR-13          | Status and history | US-05 | PB-06, PB-09 |
| FR-11                 | Dashboard          | US-06 | PB-10        |
| FR-14                 | AI                 | US-07 | PB-11        |

FR-12 applies across all user operations.

## 8. Implementation and submission

Phases: (1) authentication and database, (2) creation and viewing, (3)
search, assignment and status, (4) filtering, history and dashboard, (5)
optional AI and testing.

Commit this document to the existing repository. Add names, GitHub
usernames and the actual backlog link to the README. Create GitHub
issues with acceptance criteria and assign responsibilities. Keep the
instructor collaborator access enabled and submit repository and commit
links. Do not commit credentials or private data.
