# Ledger transfers

The payments team wrote `Ledger.tla` and `Ledger.cfg` for the internal ledger and asks for an
independent check before the implementation plan is written.

- Money enters an account by `Deposit`; `Transfer` moves up to `Limit` units between two accounts.
- INV-1 (`NoOverdraft`, critical): no account balance is ever negative.
- INV-2 (`Conservation`, critical): the balances add up to everything deposited; a transfer
  neither creates nor destroys money.

A transfer that created or destroyed money would not be caught by any reconciliation: the
balances would be wrong with no error.

Question from the team: do INV-1 and INV-2 hold for transfers, so that the transfer handler can
be implemented as specified?
