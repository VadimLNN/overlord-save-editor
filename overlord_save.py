#!/usr/bin/env python3
"""Experimental Overlord Raising Hell OSG editor. Python 3, no dependencies."""
import argparse
import struct
import zlib
from pathlib import Path

U = lambda d, o: struct.unpack_from('<I', d, o)[0]
P = lambda x: struct.pack('<I', x)
COLORS = ('brown', 'red', 'green', 'blue')

def require(ok, message):
    if not ok:
        raise ValueError(message)

def rebuild(s, records):
    # Offsets below 256 use byte pairs, later entries use uint32 pairs.
    compact = bytearray()
    wide = bytearray()
    off = 0
    for i, record in enumerate(records):
        if off < 256:
            compact.extend((i, off))
        else:
            wide += P(i) + P(off)
        off += len(record)
    k = len(compact) // 2
    require(0 < k < 128, 'Unsupported compact table size')
    h = bytearray(s[:60])
    h[55] = 0x80 | k
    struct.pack_into('<I', h, 56, len(wide)//8)
    body = compact + wide + b''.join(records)
    delta = len(h) + len(body) - len(s)
    for pos in (27,35,43,51):
        struct.pack_into('<I',h,pos,U(h,pos)+delta)
    return bytes(h + body)

def parse(blob):
    d = zlib.decompress(blob[4:])
    require(U(blob,0)==len(d) and d[4:7]==b'OSG', 'Invalid OSG container')
    n=U(d,13); o=26+8*n; m=U(d,o-6); base=o+8*m-16
    require(0<n<10000 and 0<m<10000 and o+8*m<=len(d), 'Unknown outer table')
    a=U(d,o+12)+base; b=U(d,o+20)+base
    require(0<a<b<len(d)-16, 'Invalid section offsets')
    s=d[a:b]
    counts=struct.unpack_from('<4I',d,b)
    N=U(s,56)
    k=sum(counts)-N
    require(0 < k < 128 and s[55] == 0x80 | k, 'Invalid compact record count')
    split=60+2*k
    end=split+8*N
    require(end<len(s), 'Invalid record table')
    pairs=list(struct.iter_unpack('<BB',s[60:split]))
    pairs.extend(struct.iter_unpack('<II',s[split:end]))
    require(all(i==j for j,(i,v) in enumerate(pairs)), 'Unknown record IDs')
    offs=[v for i,v in pairs]+[len(s)-end]
    require(offs[0]==0, 'Invalid first offset')
    require(all(x<y for x,y in zip(offs,offs[1:])), 'Invalid record offsets')
    r=[s[end+x:end+y] for x,y in zip(offs,offs[1:])]
    require(sum(counts)==len(r) and rebuild(s,r)==s, 'Record counts/layout mismatch')
    return d,n,o,m,base,a,b,s,r,counts

def edit(blob, targets, old_gold=None, gold=None):
    d,n,o,m,base,a,b,s,r,counts=parse(blob)
    targets=tuple(c if t is None else t for c,t in zip(counts,targets))
    require(all(c<=t<=10000 for c,t in zip(counts,targets)), 'Only increases up to 10000 per color are supported')
    new=[]; start=0
    for c,t in zip(counts,targets):
        group=r[start:start+c]; start+=c
        require(c or not t, 'Cannot clone a color with zero existing records')
        new+=group
        if t>c: new += [group[-1]]*(t-c)
    ns=bytearray(rebuild(s,new)); struct.pack_into('<I',ns,12,U(s,12)+sum(targets)-sum(counts))
    delta=len(ns)-len(s); out=bytearray(d[:a]+ns+d[b:])
    for i in list(range(19,19+8*n,8))+list(range(o,o+8*m,8)):
        v=U(d,i+4)
        if v+base>=b or i<o: struct.pack_into('<I',out,i+4,v+delta)
    struct.pack_into('<4I',out,b+delta,*targets)
    if gold is not None:
        require(old_gold is not None and 0<=old_gold<=0xffffffff and 0<=gold<=0xffffffff, 'Specify valid --current-gold and --gold')
        needle=P(old_gold); hits=[i for i in range(len(d)-3) if d[i:i+4]==needle]
        require(len(hits)==2 and all(not a<=i<b for i in hits), f'Expected exactly two gold fields outside minion section; found {hits}')
        for i in hits: struct.pack_into('<I',out,i+(delta if i>=b else 0),gold)
    result=P(len(out))+zlib.compress(out,5)
    require(parse(result)[-1]==targets, 'Output validation failed')
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('save',type=Path); p.add_argument('-o','--output',type=Path)
    p.add_argument('--all',type=int,help='Target count for all colors')
    for color in COLORS: p.add_argument('--'+color,type=int)
    p.add_argument('--current-gold',type=int); p.add_argument('--gold',type=int)
    p.add_argument('--info',action='store_true')
    args=p.parse_args()
    try:
        blob=args.save.read_bytes(); counts=parse(blob)[-1]
        print('Current:',dict(zip(COLORS,counts)))
        if args.info: return
        targets=[getattr(args,c) if getattr(args,c) is not None else args.all for c in COLORS]
        require(any(t is not None for t in targets) or args.gold is not None,'No changes requested')
        output=args.output or args.save.with_name('modified_'+args.save.name)
        require(output.resolve()!=args.save.resolve(),'Refusing to overwrite source')
        result=edit(blob,targets,args.current_gold,args.gold)
        with output.open('xb') as f: f.write(result)
        print('New:',dict(zip(COLORS,parse(result)[-1]))); print('Saved:',output)
    except (ValueError,OSError,struct.error,zlib.error) as e: p.exit(1,f'Error: {e}\n')
if __name__=='__main__': main()

