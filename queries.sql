-- D12: Ledger API database queries
-- Example account: Sai
-- Account ID: 4ed95672-87e5-4363-a07b-9a36757b5052


-- 1. Calculate account balance from immutable ledger entries.
-- CREDIT increases balance; DEBIT decreases balance.
-- COALESCE returns zero when the account has no entries.

SELECT
    COALESCE(
        SUM(
            CASE
                WHEN entry_type = 'CREDIT' THEN amount_minor
                WHEN entry_type = 'DEBIT' THEN -amount_minor
            END
        ),
        0
    ) AS balance_minor
FROM ledger_entries
WHERE account_id = '4ed95672-87e5-4363-a07b-9a36757b5052';


-- 2. Retrieve an account's ledger history.
-- Newest entries first, with ID as a deterministic tie-breaker.

SELECT
    id,
    transfer_id,
    entry_type,
    amount_minor,
    currency,
    created_at
FROM ledger_entries
WHERE account_id = '4ed95672-87e5-4363-a07b-9a36757b5052'
ORDER BY created_at DESC, id DESC;