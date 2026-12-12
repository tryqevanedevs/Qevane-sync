# Sync

Reuse Indexer normalization and RPC transport. Commit block and cursor in one SQLite transaction. Compare checkpoint hash before resuming and parentHash during traversal. A configured confirmation delay is not finality. Use a dedicated database and single worker.
