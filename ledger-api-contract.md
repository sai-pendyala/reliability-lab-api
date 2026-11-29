# Ledger API Contract

## 1. Purpose

This document defines the HTTP API contract for the
simulated Ledger API.

It specifies the resources, endpoints, request and
response structures, HTTP status codes, validation
rules, and idempotency behaviour.

The contract serves as the agreement between API
clients and the backend implementation.

## 2. Scope

### In scope
- Account management
- Money transfers between accounts
- Immutable debit and credit ledger entries
- Transfer idempotency
- Consistent API error responses
- Account ledger history and pagination

### Out of scope
- Real money movement
- Payment gateway integration
- Authentication and authorization
- Foreign exchange
- Transfer fees

## 3. API conventions

### Data format
- JSON for request and response bodies.
- Content-Type: application/json for JSON requests.
- Error responses use application/problem+json.

### Resource identifiers
- UUIDs are used for account, transfer and ledger entry IDs.

### Monetary values
- All monetary amounts are represented as integer minor units.
- Never use floating-point values for money.
- Currency codes follow the three-letter ISO 4217 format.
- The initial implementation supports INR only.

### Timestamps
- Timestamps use ISO 8601 format.
- All timestamps are represented in UTC.

### Pagination
- Query parameters: limit and offset.
- Default limit: 20.
- Maximum limit: 100.
- Default offset: 0.
- Ledger entries are returned newest first, with a unique ID
  as a secondary sort key.

### Error handling
- Errors follow RFC 9457 Problem Details.
- Content-Type: application/problem+json.
- Application-specific machine-readable error codes
  are included where appropriate.
- Internal implementation details and sensitive information
  must never be exposed.

#### Standard error response structure

All error responses use the RFC 9457 Problem Details format:

- type: Problem type URI.
- title: Short human-readable summary.
- status: HTTP status code.
- detail: Explanation of the specific error.
- instance: Optional URI identifying the occurrence.
- code: Application-specific machine-readable error code,
  included where applicable.

Example:

Content-Type: application/problem+json

```json
{
  "type": "about:blank",
  "title": "Conflict",
  "status": 409,
  "detail": "The source account has insufficient funds.",
  "code": "INSUFFICIENT_FUNDS"
}
```

### Idempotency
- POST /transfers requires an Idempotency-Key header.
- The same key and identical payload must not create
  duplicate transfers.
- Reusing a key with a different payload returns HTTP 409.

### URL conventions
- Resource names use lowercase plural nouns.
- Resource identifiers appear in path parameters.
- Query parameters are used for filtering and pagination.
- No API version prefix is used in this initial project.

## 4. Account endpoints

### 4.1 Create account

**Endpoint:** POST /accounts

**Purpose:** Creates a new account.

#### Request headers

- Content-Type: application/json

#### Request body

| Field | Type | Required | Description |
|---|---|---|---|
| name | string | Yes | Account display name, 1–100 characters |
| currency | string | Yes | Supported currency code; initially INR only |

Example:

```json
{
  "name": "Sai",
  "currency": "INR"
}
```

#### Validation rules

- Name must not be empty or whitespace.
- Name must not exceed 100 characters.
- Currency must be INR.
- Client must not supply server-managed fields such as
  id, balance_minor or created_at.
- Unknown fields are rejected.

#### Successful response

**Status:** 201 Created

**Headers:**
- Content-Type: application/json
- Location: URI of the newly created account

Response body:

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "Sai",
  "currency": "INR",
  "balance_minor": 0,
  "created_at": "2026-11-28T08:30:00Z"
}
```

#### Error responses

| Condition | HTTP status |
|---|---|
| Malformed JSON | 400 |
| Invalid name | 422 |
| Unsupported currency | 422 |
| Unknown request fields | 422 |
| Unexpected server failure | 500 |

All errors follow the API-wide RFC 9457 error format.

### 4.2 List accounts

**Endpoint:** GET /accounts

**Purpose:** Retrieves a paginated collection of accounts.

#### Query parameters

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| limit | integer | No | 20 | Maximum records to return; range 1–100 |
| offset | integer | No | 0 | Number of records to skip; minimum 0 |

#### Ordering
- Accounts are returned newest first.
- Ordering is created_at DESC, then id DESC for deterministic ordering.

#### Response metadata
- total represents the total number of matching accounts before pagination is applied.

#### Successful response

**Status:** 200 OK

Response body:

```json
{
  "items": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "name": "Sai",
      "currency": "INR",
      "balance_minor": 1000000,
      "created_at": "2026-11-28T08:30:00Z"
    }
  ],
  "limit": 20,
  "offset": 0,
  "total": 1
}
```

#### Empty collection

An empty collection returns 200 OK:

```json
{
  "items": [],
  "limit": 20,
  "offset": 0,
  "total": 0
}
```

#### Error responses

| Condition | HTTP status |
|---|---|
| Invalid limit | 422 |
| Negative offset | 422 |
| Unexpected server failure | 500 |

All errors follow the API-wide RFC 9457 error format.

### 4.3 Retrieve account

**Endpoint:** GET /accounts/{account_id}

**Purpose:** Retrieves an individual account by its UUID.

#### Path parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| account_id | UUID | Yes | Unique account identifier |

#### Successful response

**Status:** 200 OK

Response body:

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "Sai",
  "currency": "INR",
  "balance_minor": 1000000,
  "created_at": "2026-11-28T08:30:00Z"
}
```

#### Error responses

| Condition | HTTP status |
|---|---|
| Invalid UUID format | 422 |
| Account doesn't exist | 404 |
| Unexpected server failure | 500 |

All errors follow the API-wide RFC 9457 error format.

### 4.4 Retrieve account ledger entries

**Endpoint:** GET /accounts/{account_id}/entries

**Purpose:** Retrieves the debit and credit entries associated
with a specific account.

#### Path parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| account_id | UUID | Yes | Unique account identifier |

#### Query parameters

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| limit | integer | No | 20 | Maximum entries to return; range 1–100 |
| offset | integer | No | 0 | Number of entries to skip; minimum 0 |

#### Ordering

- Entries are returned newest first.
- created_at DESC is the primary ordering.
- Entry UUID DESC is the secondary ordering.

#### Response metadata

- total represents the total number of matching ledger entries for the account before pagination is applied.

#### Successful response

**Status:** 200 OK

Response body:

```json
{
  "items": [
    {
      "id": "850e8400-e29b-41d4-a716-446655440000",
      "account_id": "550e8400-e29b-41d4-a716-446655440000",
      "transfer_id": "750e8400-e29b-41d4-a716-446655440000",
      "entry_type": "CREDIT",
      "amount_minor": 200000,
      "currency": "INR",
      "created_at": "2026-11-28T10:00:00Z"
    }
  ],
  "limit": 20,
  "offset": 0,
  "total": 1
}
```

#### Empty collection

If the account exists but has no ledger entries,
return 200 OK with an empty items array.

#### Error responses

| Condition | HTTP status |
|---|---|
| Invalid account UUID | 422 |
| Account doesn't exist | 404 |
| Invalid limit or offset | 422 |
| Unexpected server failure | 500 |

All errors follow the API-wide RFC 9457 error format.

### 4.5 Create transfer

**Endpoint:** POST /transfers

**Purpose:** Transfers funds between two existing accounts.

#### Request headers

| Header | Required | Description |
|---|---|---|
| Content-Type | Yes | application/json |
| Idempotency-Key | Yes | Unique client-generated request key (1–255 characters) |

#### Idempotency key rules:
- Keys must not be empty or whitespace-only.
- Key comparison is case-sensitive.
- Leading and trailing whitespace is removed before validation and comparison.
- Maximum length is 255 characters after trimming.

#### Request body

| Field | Type | Required | Description |
|---|---|---|---|
| source_account_id | UUID | Yes | Source account |
| destination_account_id | UUID | Yes | Destination account |
| amount_minor | Integer | Yes | Positive transfer amount in paise |

Example:

```json
{
  "source_account_id": "550e8400-e29b-41d4-a716-446655440000",
  "destination_account_id": "650e8400-e29b-41d4-a716-446655440000",
  "amount_minor": 200000
}
```

Currency is derived from the accounts and is not accepted
as a client-supplied field.

#### Validation rules

- Both account identifiers must be valid UUIDs.
- Both accounts must exist.
- Source and destination accounts must be different.
- Amount must be a positive integer within the PostgreSQL BIGINT range.
- Source account must have sufficient funds.
- Both accounts must use the same supported currency.
- Destination account balance must not exceed the maximum BIGINT value after the transfer.
- Unknown request fields are rejected.

The current implementation supports INR only. Currency compatibility remains a defensive business invariant for future extensibility.

#### Successful response

**Status:** 201 Created

**Headers:**
- Content-Type: application/json
- Location: URI of the newly created transfer

Response body:

```json
{
  "id": "750e8400-e29b-41d4-a716-446655440000",
  "source_account_id": "550e8400-e29b-41d4-a716-446655440000",
  "destination_account_id": "650e8400-e29b-41d4-a716-446655440000",
  "amount_minor": 200000,
  "currency": "INR",
  "status": "POSTED",
  "created_at": "2026-11-28T10:00:00Z"
}
```

#### Idempotency behaviour

- Every transfer request requires an Idempotency-Key header.
- A new key processes the transfer.
- Idempotency keys are globally unique across successfully committed transfers in this unauthenticated API.
- Reusing a key with an identical payload returns the original response without creating another transfer.
- The original HTTP status, response body and Location header are replayed.
- Reusing a key with a different payload returns 409 Conflict.
- Payload comparison is based on normalized request field values after validation, not the order or whitespace of JSON properties.
- UUID values are compared in their canonical representation.
- Idempotency records are committed atomically with successful transfers.
- Failed requests that do not commit a transfer do not consume the idempotency key.
- The same key can therefore be retried after a failed transaction.
- Idempotency keys are persisted alongside their associated transfer records.
- Database uniqueness constraints enforce key uniqueness.
- Concurrent requests using the same key must not create duplicate transfers or ledger entries.

#### Atomicity

A successful transfer must atomically:
- Create the transfer record.
- Create the debit ledger entry.
- Create the credit ledger entry.
- Update the source account balance.
- Update the destination account balance.
- Persist the idempotency record.

All operations commit together or roll back together.

No partially completed transfer is allowed.

The operation must preserve these invariants:
- Account balances must never become negative.
- Every successfully posted transfer generates exactly two
  immutable ledger entries: one debit and one credit.
- The debit and credit entries must have the same amount and currency.

#### Error responses

| Condition | HTTP status |
|---|---|
| Malformed JSON | 400 |
| Missing or empty Idempotency-Key | 400 |
| Idempotency-Key exceeds 255 characters | 400 |
| Invalid UUID format | 422 |
| Invalid or non-positive amount | 422 |
| Amount exceeds BIGINT maximum	| 422 | 
| Same source and destination | 422 |
| Account doesn't exist | 404 |
| Insufficient funds | 409 |
| Currency mismatch | 409 |
| Destination balance would exceed BIGINT maximum	| 409 |
| Idempotency key reused with different payload | 409 |
| Database unavailable | 503 |
| Unexpected server failure | 500 |

All errors follow the API-wide RFC 9457 error format.

### 4.6 Retrieve transfer

**Endpoint:** GET /transfers/{transfer_id}

**Purpose:** Retrieves an existing transfer by its UUID.

#### Path parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| transfer_id | UUID | Yes | Unique transfer identifier |

#### Successful response

**Status:** 200 OK

Response body:

```json
{
  "id": "750e8400-e29b-41d4-a716-446655440000",
  "source_account_id": "550e8400-e29b-41d4-a716-446655440000",
  "destination_account_id": "650e8400-e29b-41d4-a716-446655440000",
  "amount_minor": 200000,
  "currency": "INR",
  "status": "POSTED",
  "created_at": "2026-11-28T10:00:00Z"
}
```

#### Error responses

| Condition | HTTP status |
|---|---|
| Invalid UUID format | 422 |
| Transfer doesn't exist | 404 |
| Unexpected server failure | 500 |

All errors follow the API-wide RFC 9457 error format.