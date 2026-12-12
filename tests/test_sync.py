import sqlite3, unittest
from sync import batch
class Index:
    quantity=lambda self,v:int(v,16)
    hash32=lambda self,v:v
    def initialize(self,db):db.execute("CREATE TABLE IF NOT EXISTS blocks (chain_id INTEGER,number INTEGER,hash TEXT,observation TEXT,PRIMARY KEY(chain_id,number))")
    def normalize(self,b):return {"number":int(b["number"],16),"hash":b["hash"]}
    def rpc(self,url,m,p):
        if m=="eth_chainId":return "0x1"
        if m=="eth_blockNumber":return "0x5"
        n=int(p[0],16);return {"number":hex(n),"hash":str(n),"parentHash":str(n-1)}
class TestSync(unittest.TestCase):
    def test_resume(self):
        db=sqlite3.connect(":memory:");i=Index()
        self.assertEqual(batch(db,i,"unused",1,1,1,2)["nextHeight"],3)
        self.assertEqual(batch(db,i,"unused",1,1,1,10)["processed"],2)
        self.assertEqual(db.execute("SELECT count(*) FROM blocks").fetchone()[0],4)
        db.execute("UPDATE sync_cursor SET last_hash='fork'")
        with self.assertRaisesRegex(RuntimeError,"fork"):batch(db,i,"unused",1,1)
    def test_chain_mismatch(self):
        with self.assertRaisesRegex(RuntimeError,"Chain mismatch"):batch(sqlite3.connect(":memory:"),Index(),"unused",2,0)
