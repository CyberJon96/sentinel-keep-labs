"""Offline-only input reconstruction, with no paid collector."""
from design import *
def check():
    raw=(base/'protocol.json').read_bytes()
    assert sha(raw)=='d951013c2174c0944c56ea196cf73327171120a8103de6f5f73e53bede94b350'
    p=json.loads(raw)
    assert p==protocol()
    print('Verified original protocol and all',len(p['matrix']),'serialized request hashes.')
if __name__=='__main__':check()
