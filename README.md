# Qevane sync

Bounded historical backfill using the existing Python Qevane Indexer and durable SQLite checkpoints.

Part of [Qevane Engineering](https://github.com/tryqevanedevs), targeting [@Enter_Elysium](https://x.com/Enter_Elysium).

## Usage

```sh
git clone https://github.com/tryqevanedevs/Qevane-indexer.git ../Qevane-indexer
 git -C ../Qevane-indexer checkout 7c7ee54e027257626803de2f5ffb0587bf78dc5f
python3 -m unittest discover -s tests
python3 sync.py --indexer ../Qevane-indexer --rpc http://127.0.0.1:8545 --chain-id 1 --start 42 --db history.sqlite
```

## Trust boundaries

One process per database; bounded backfill, last-block and parent checks. Operator intervention on fork detection, not automatic deep reorg recovery. Chain ID and RPC must be configured.

[Design notes](docs/ARCHITECTURE.md) · [Security](SECURITY.md)
