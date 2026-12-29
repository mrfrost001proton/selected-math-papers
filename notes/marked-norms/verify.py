#!/usr/bin/env python3
"""Exact verification, NOT a compact evaluator for H_b.
Small-fibre oracles are constructed by enumeration ONLY for testing.
The recovery routine never reads the hidden scalar or the reference labels.
Standard library only.  Run: python verify.py
"""
from dataclasses import dataclass
from math import gcd
import json, sys
from pathlib import Path

def prime_factors(n):
    out, d = [], 2
    while d*d <= n:
        if n%d == 0:
            out.append(d)
            while n%d == 0: n //= d
        d += 1
    if n > 1: out.append(n)
    return out

def trim(a):
    while a and not a[-1]: a.pop()
    return a

def pgcd(a,b,p):
    a,b = trim(a[:]),trim(b[:])
    while b:
        r=a[:]; inv=pow(b[-1],-1,p)
        while len(r)>=len(b):
            c,d=r[-1]*inv%p,len(r)-len(b)
            for i,t in enumerate(b): r[i+d]=(r[i+d]-c*t)%p
            trim(r)
        a,b=b,r
    if not a: return []
    inv=pow(a[-1],-1,p)
    return [t*inv%p for t in a]

@dataclass(frozen=True)
class Field16:
    """Polynomial arithmetic modulo u^16+a*u+d."""
    p:int
    a:int
    d:int
    def const(self,v): return (v%self.p,)+(0,)*15
    @property
    def zero(self): return self.const(0)
    @property
    def one(self): return self.const(1)
    @property
    def u(self): return (0,1)+(0,)*14
    def add(self,x,y): return tuple((s+t)%self.p for s,t in zip(x,y))
    def sub(self,x,y): return tuple((s-t)%self.p for s,t in zip(x,y))
    def mul(self,x,y):
        v=[0]*31
        for i,s in enumerate(x):
            if s:
                for j,t in enumerate(y):
                    if t: v[i+j]+=s*t
        for i in range(30,15,-1):
            c=v[i]%self.p
            v[i-16]-=self.d*c; v[i-15]-=self.a*c
        return tuple(s%self.p for s in v[:16])
    def pow(self,x,e):
        if e<0: raise ValueError('Negative exponent')
        y=self.one
        while e:
            if e&1: y=self.mul(y,x)
            e>>=1
            if e: x=self.mul(x,x)
        return y
    def inv(self,x):
        if x==self.zero: raise ZeroDivisionError
        y=self.pow(x,self.p**16-2)
        assert self.mul(x,y)==self.one
        return y
    def irreducible(self):
        # Rabin criterion; 2 is the only prime divisor of 16.
        w=self.u; f=[self.d,self.a]+[0]*14+[1]
        for i in range(1,17):
            w=self.pow(w,self.p)
            if i==8 and pgcd(f,list(self.sub(w,self.u)),self.p)!=[1]:
                return False
        return w==self.u

def choose_field(p):
    for a in range(1,p):
        for d in range(1,p):
            F=Field16(p,a,d)
            if F.irreducible(): return F
    raise AssertionError('Sparse family exhausted')

def choose_zeta(F,b,factors=None):
    assert (F.p**16-1)%b==0
    factors=prime_factors(b) if factors is None else factors
    for t in range(F.p):
        z=F.pow(F.add(F.u,F.const(t)),(F.p**16-1)//b)
        if F.pow(z,b)==F.one and all(F.pow(z,b//l)!=F.one for l in factors):
            return z,t
    raise AssertionError('Root search family exhausted')

def add(P,Q,p):
    if P is None: return Q
    if Q is None: return P
    x,y=P; v,w=Q
    if x==v and (y+w)%p==0: return None
    t=(3*x*x*pow(2*y,-1,p) if x==v else (w-y)*pow(v-x,-1,p))%p
    X=(t*t-x-v)%p
    return X,(t*(x-X)-y)%p

def mul(k,P,p):
    Q=None
    while k:
        if k&1: Q=add(Q,P,p)
        P=add(P,P,p); k>>=1
    return Q

def recover_scalar(Q,G,n,F,H,zi,eta,an):
    """Reduction H oracle -> discrete logarithm; no claim to implement H.
    Exactly 2*(ceil(log2(n))+1) oracle calls, ell doublings, ell+1 adds.
    """
    calls=0
    def orient(P):
        nonlocal calls
        h=H(P); hp=H(add(P,G,F.p)); calls+=2
        return F.mul(eta,F.sub(hp,F.mul(zi,h)))
    ell=(n-1).bit_length(); R=Q; v=orient(R); B=0
    for _ in range(ell):
        R=add(R,R,F.p); w=orient(R); vv=F.mul(v,v)
        bit=int(w!=vv)
        # This assertion is a verification check, not an algorithmic gate.
        assert vv==(F.mul(an,w) if bit else w)
        B=2*B+bit; v=w
    return (n*B+(1<<ell)-1)//(1<<ell),calls

FIBRES=[(67,79,(2,22),1153),(79,67,(1,18),97),
        (349,313,(2,109),449),(733,691,(6,174),337),
        (967,907,(1,88),10529),(97,79,(1,28),51)]

def verify_small(fibre):
    p,n,G,b=fibre
    assert gcd(n,b)==1 and pow(p,16,b)==1 and pow(p,8,b)!=1
    F=choose_field(p); z,t=choose_zeta(F,b)
    zi=F.pow(z,b-1); c=n*pow(2,-1,b)%b
    zc,zmc=F.pow(z,c),F.pow(z,(-c)%b)
    eta=F.mul(zc,F.inv(F.sub(z,zi)))
    delta=F.mul(F.sub(z,zi),F.sub(zmc,zc)); an=F.pow(z,n)
    assert delta!=F.zero and an!=F.one
    # Enumeration ONLY to make independent reference data for these small tests.
    pts=[]; P=None
    for _ in range(n): pts.append(P); P=add(P,G,p)
    assert P is None and len(set(pts))==n
    curve_size=1+sum(1 for x in range(p) for y in range(p) if (y*y-x*x*x-7)%p==0)
    assert curve_size==n
    powers=[F.one]
    for _ in range(n-1): powers.append(F.mul(powers[-1],z))
    hs=[]; pos,neg=zmc,zc
    for _ in range(n):
        hs.append(F.add(pos,neg)); pos,neg=F.mul(pos,z),F.mul(neg,zi)
    Htab=dict(zip(pts,hs)); s=F.add(z,zi)
    for r,P in enumerate(pts):
        assert hs[r]==hs[(-r)%n]
        defect=F.sub(F.add(hs[(r+1)%n],hs[(r-1)%n]),F.mul(s,hs[r]))
        assert defect==(delta if r==0 else F.zero)
        assert F.mul(eta,F.sub(hs[(r+1)%n],F.mul(zi,hs[r])))==powers[r]
        found,calls=recover_scalar(P,G,n,F,Htab.__getitem__,zi,eta,an)
        assert found==r
        X,Y,Z=(0,1,0) if P is None else (P[0],P[1],1)
        den=(Y*Y-7*Z*Z)%p; assert den!=0
        u=X*X*pow(den,-1,p)%p
        assert (1-pow(u,p-1,p))%p==int(P is None)
    roots=[r for r in range(n) if (r*r+r+1)%n==0]; assert len(roots)==2
    align={str(r):[(e,sgn) for e in range(16) for sgn in (-1,1)
                   if (r-sgn*pow(p,e,b))%b==0] for r in roots}
    assert all(align.values()) if p==97 else not any(align.values())
    freq={}
    for h in hs: freq[h]=freq.get(h,0)+1
    return dict(q=p,n=n,b=b,field_polynomial=f'u^16+{F.a}u+{F.d}',
                zeta_seed=f'u+{t}',c=c,points_checked=n,
                oracle_calls_per_recovery=calls,largest_value_fibre=max(freq.values()),
                CM_least_roots=roots,CM_alignment=align,
                orientation_and_recovery='PASS',green_equation='PASS',origin_indicator='PASS')


def verify_secp():
    p=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
    n=115792089237316195423570985008687907852837564279074904382605163141518161494337
    b=733750304412278613618480432299585967297642727005020058270749377485
    G=(int('79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798',16),
       int('483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8',16))
    factors=[3,5,7,13,17,37,113,241,593,5233,7793,13441,23833,36017,
             918497,1499921,3243397,3437617,7322137]
    product=1
    for l in factors:
        assert prime_factors(l)==[l]
        product*=l
    assert product==b and gcd(n,b)==1
    assert pow(p,16,b)==1 and pow(p,8,b)!=1
    assert (G[1]**2-G[0]**3-7)%p==0 and mul(n,G,p) is None
    F=Field16(p,1,9)
    assert F.irreducible()
    z,t=choose_zeta(F,b,factors)
    assert t==0
    zi=F.pow(z,b-1); c=n*pow(2,-1,b)%b
    zc,zmc=F.pow(z,c),F.pow(z,(-c)%b)
    eta=F.mul(zc,F.inv(F.sub(z,zi)))
    an=F.pow(z,n); ani=F.pow(z,(-n)%b)
    scalars=[0,1,(n-1)//2,(n+1)//2,n-2,n-1]
    checked=[]
    for r in scalars:
        Q=mul(r,G,p); R=Q; ri=r
        v=F.pow(z,r%b); vi=F.pow(zi,r%b)
        Htab={}
        def put(P,h):
            if P in Htab: assert Htab[P]==h
            Htab[P]=h
        # Make ONLY the oracle entries this test needs, using the known test scalar.
        # This is not a procedure for constructing H for unknown points.
        for _ in range((n-1).bit_length()+1):
            h=F.add(F.mul(zmc,v),F.mul(zc,vi))
            hp=F.add(F.mul(zmc,F.mul(z,v)),F.mul(zc,F.mul(zi,vi)))
            put(R,h); put(add(R,G,p),hp)
            wrap=(2*ri>=n)
            ri=(2*ri)%n; R=add(R,R,p)
            v=F.mul(v,v); vi=F.mul(vi,vi)
            if wrap: v,vi=F.mul(v,ani),F.mul(vi,an)
        found,calls=recover_scalar(Q,G,n,F,Htab.__getitem__,zi,eta,an)
        assert found==r and calls==514
        checked.append(str(r))
    roots=[int('5363ad4cc05c30e0a5261c028812645a122e22ea20816678df02967c1b23bd72',16),
           int('ac9c52b33fa3cf1f5ad9e3fd77ed9ba4a880b9fc8ec739c2e0cfc810b51283ce',16)]
    for x in roots:
        assert 0<=x<n and (x*x+x+1)%n==0
        assert all((x-sign*pow(p,e,b))%b for e in range(16) for sign in (-1,1))
    return dict(p=str(p),n=str(n),b=str(b),c=str(c),field_polynomial='u^16+u+9',
                field_irreducible=True,zeta_seed='u',zeta_exact_order=True,
                ord_b_p=16,CM_non_alignment=True,scalar_tests=checked,
                oracle_calls_per_recovery=514,
                scope='Six known-scalar tests of the reduction, NOT a compact evaluator for H')

if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled; do not use python -O.')
    small = [verify_small(fibre) for fibre in FIBRES]
    result = {
        'scope': 'Exact tests of reductions; reference H oracles are not compact evaluators.',
        'fibres': small,
        'total_points_checked': sum(row['n'] for row in small),
        'secp256k1': verify_secp(),
    }
    output = Path(__file__).with_name('results.json')
    output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print('PASS: all', result['total_points_checked'], 'small-fibre points; six known-scalar secp256k1 tests.')
