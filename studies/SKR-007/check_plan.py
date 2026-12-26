"""Offline-only input reconstruction, with no paid collector."""
from design import *
def check():
    raw=(base/'protocol.json').read_bytes()
    assert sha(raw)=='b995d9a6e3cea1f2a776544e6f2d80840c4ffc65d5cc3dee369ad35b7a4afb08'
    p=json.loads(raw)
    assert p==protocol()
    print('Verified original protocol and all',len(p['matrix']),'serialized request hashes.')
if __name__=='__main__':check()
