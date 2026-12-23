"""Procedural tileable knit and nap material maps, generated in the Blender runtime."""
import math, pathlib, zlib, struct
import numpy as np
D=pathlib.Path(__file__).resolve().parent/"tex"
D.mkdir(exist_ok=True)

def png(file, rgb):
    h,w,c=rgb.shape
    def chunk(tag,x):return struct.pack('>I',len(x))+tag+x+struct.pack('>I',zlib.crc32(tag+x)&0xffffffff)
    buf=zlib.compress(b''.join(b'\0'+row.tobytes() for row in rgb),7)
    file.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',buf)+chunk(b'IEND',b''))

def save(name,h,brightness,relief):
    dx,dy=[np.roll(h,1,axis)-np.roll(h,-1,axis) for axis in (1,0)]
    # Image rows are top-to-bottom. Export tangent space is +Y up.
    n=np.dstack([dx*relief,-dy*relief,np.ones_like(dx)])
    n/=np.linalg.norm(n,axis=-1,keepdims=True)
    png(D/(name+'-n.png'),np.clip(128+127*n,0,255).astype('uint8'))
    a=np.clip(255*brightness,0,255).astype('uint8')
    png(D/(name+'.png'),np.stack([a,a,a],axis=-1))

def generate():
    rng=np.random.default_rng(911)
    w=384
    x=(np.arange(w)[None,:]+.5)/w
    y=(np.arange(w)[:,None]+.5)/w
    for key in ['knit','rib','plush']:
        grain=rng.normal(size=(w,w))
        if key=='plush':
            h=grain*.018
            for i in range(5):
                h=(np.roll(h,1,0)+h+np.roll(h,-1,0))*.34
            save(key,h,.985+h*1.55+grain*.016,10)
            continue
        # Raise two alternating yarn strands per course and interleave their ends.
        X=x*8
        Y=y*8
        if key=='rib':
            X=X*2
            Y=Y*1.5
        axis=np.abs((X+.5)%1-.5)
        stitch=np.zeros((w,w))
        for offset in (-1,0,1):
            v=Y%1+offset
            along=axis*.41+(v-.48)*.91
            across=axis*.94-(v-.48)*.32-.234
            r=np.sqrt((across/.262)**2+(along/.79)**2)
            yarn=np.maximum(0,1-r*r)**.61
            yarn+=yarn*.064*np.sin(49*across+27*along)
            stitch=np.maximum(yarn,stitch)
        if key=='rib':
            broad=(.5+.5*np.cos(X*np.pi))**.55
            stitch=.59*stitch+.68*broad
        h=stitch+.024*grain
        save(key,h,.65+.348*stitch+grain*.025,1.55)
if __name__=='__main__':generate()
