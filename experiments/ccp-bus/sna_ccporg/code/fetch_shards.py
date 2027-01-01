import sys; sys.path.insert(0,__import__('os').path.dirname(__file__))
import fetch
for i in range(256):
    b=fetch.get(f"https://ccporg.org/firstscreen/direct-{i:03d}.json")
    print(i,len(b) if b is not None else None,flush=True)
