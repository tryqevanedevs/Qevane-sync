import argparse, importlib.util, json, sqlite3, time
from pathlib import Path

def load_indexer(directory):
    spec=importlib.util.spec_from_file_location("qevane_indexer",Path(directory)/"indexer.py")
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def batch(db, idx, rpc_url, chain_id, start, confirmations=12, limit=100):
    if not 0<=start or not 0<=confirmations or not 1<=limit<=1000:
        raise ValueError("Invalid range")
    if idx.quantity(idx.rpc(rpc_url,"eth_chainId",[]))!=chain_id:
        raise RuntimeError("Chain mismatch")
    idx.initialize(db)
    db.execute("CREATE TABLE IF NOT EXISTS sync_cursor (chain_id INTEGER PRIMARY KEY, next_height INTEGER NOT NULL, last_hash TEXT)")
    row=db.execute("SELECT next_height,last_hash FROM sync_cursor WHERE chain_id=?",(chain_id,)).fetchone()
    height,last=row if row else (start,None)
    if last:
        prior=idx.rpc(rpc_url,"eth_getBlockByNumber",[hex(height-1),False])
        if idx.hash32(prior["hash"])!=last:
            raise RuntimeError("Checkpoint fork detected")
    tip=idx.quantity(idx.rpc(rpc_url,"eth_blockNumber",[]))
    count=0
    while height<=tip-confirmations and count<limit:
        raw=idx.rpc(rpc_url,"eth_getBlockByNumber",[hex(height),False])
        obs=idx.normalize(raw)
        if obs["number"]!=height or (last and idx.hash32(raw["parentHash"])!=last):
            raise RuntimeError("Block continuity failure")
        obs["chainId"]=chain_id
        with db:
            db.execute("INSERT INTO blocks VALUES (?, ?, ?, ?) ON CONFLICT(chain_id, number) DO UPDATE SET hash=excluded.hash, observation=excluded.observation",(chain_id,height,obs["hash"],json.dumps(obs)))
            db.execute("INSERT INTO sync_cursor VALUES (?, ?, ?) ON CONFLICT(chain_id) DO UPDATE SET next_height=excluded.next_height,last_hash=excluded.last_hash",(chain_id,height+1,obs["hash"]))
        last=obs["hash"];height+=1;count+=1
    return {"nextHeight":height,"processed":count,"chainAuthenticated":False}

def main():
    p=argparse.ArgumentParser()
    for k in ("indexer","rpc","db"):p.add_argument("--"+k,required=True)
    for k in ("chain-id","start"):p.add_argument("--"+k,required=True,type=int)
    p.add_argument("--confirmations",type=int,default=12)
    p.add_argument("--limit",type=int,default=100)
    p.add_argument("--watch",action="store_true")
    a=p.parse_args();idx=load_indexer(a.indexer)
    with sqlite3.connect(a.db) as db:
        while True:
            print(json.dumps(batch(db,idx,a.rpc,a.chain_id,a.start,a.confirmations,a.limit)),flush=True)
            if not a.watch:break
            time.sleep(5)
if __name__=="__main__":main()
