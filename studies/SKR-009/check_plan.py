"""Offline-only input reconstruction, with no paid collector."""
from design import *
def check():
    raw=(base/'protocol.json').read_bytes()
    assert sha(raw)=='ef1727b8a9a8b33f4e536ee51cf4327370e3d47133395bbb70b54ab91a0f7c15'
    p=json.loads(raw)
    assert p==protocol()
    print('Verified original protocol and all',len(p['matrix']),'serialized request hashes.')
if __name__=='__main__':check()
