from asm import parse
from codec import encode,decode
from pathlib import Path
spec=['1a6705000000 6ee206000000 b13b80470100 fb2508000000',
      '9809 6e4d000000 26 3d2d0200','8f7b020000 e30502 fb20000000 30e3020000']
for m,ext in enumerate(['asm','json','csv'],1):
    rows=list(parse(m,Path('spec.'+ext).read_text()))
    assert [encode(m,r).hex() for r in rows]==spec[m-1].split()
    print(m,'OK')
