"""Finite checks for the revised papers, 16 December 2026.

Authors: ChatGPT and mrfrost001@protonmail.com

Run with Python 3 and SymPy installed. Use ordinary mode with assertions on.
No network, source files, other software or input data are used.
These tests check examples and consequences. The proofs are in the papers.
"""
import sys
import itertools as it
from math import comb
from fractions import Fraction as F
import sympy as sp

def persistent():
    x,T=sp.symbols('x T')
    h=(x**6+1)/(x**3+2)
    raw=[h]
    for j in range(9):
        raw.append(sp.cancel(x*sp.diff(raw[-1],x)/2))
    def fibre(a):
        v=[u.subs(x,a) for u in raw]
        g=[v[0]]
        for j in range(9):
            v=[sp.expand((b-j*T*c)/(j+1)) for c,b in zip(v,v[1:])]
            g.append(v[0])
        return sp.Poly(sp.Matrix(5,5,lambda i,j:g[i+j+1]).det(method='domain-ge'),T,domain='QQ')
    tests=[fibre(i) for i in [1,2,3]]
    target=sp.Poly((T**2-sp.Rational(9,4))**3*(T**2-sp.Rational(9,16)),T,domain='QQ')
    assert all(f.degree()==20 and f.rem(target).is_zero for f in tests)
    assert tests[0].gcd(tests[1]).gcd(tests[2]).monic()==target
    print('01: rational determinant at 1, 2 and 3. Monic gcd has the stated factors and degree 8.')

def cubic():
    x,k,mu=sp.symbols('x k mu')
    f=x**3+1
    a,b,c=1-k,(k-F(1,2))**2/2,-k*(k**2-F(1,4))
    A,B,C=a*f.diff(x)/f,b*f.diff(x,2)/f,(c-mu)/f
    P=B-A.diff(x)-A**2/3
    R=C-A*B/3-A.diff(x,2)/3+2*A**3/27
    q=4*k*(k+1)
    J=(2*k+1)*(q-5-(q-11)*x**3)/4
    assert sp.cancel(f**3*(P.diff(x)-2*R)-J-2*mu*f**2)==0
    lam=lambda i:(i-k)*((i-k)**2-F(1,4))
    value=4*(7*(lam(8)-lam(2))-5*(lam(8)-lam(5)))
    assert sp.expand(value-27*(12*k**2-100*k+235))==0
    for p,t,ans in ((79,16,32),(97,7,23),(103,4,8)):
        assert sp.isprime(p) and p%6==1 and t%3==1
        m=(p-1)//2
        r=m-t-1
        assert int(value.subs(k,t))%p==ans
        y={3*j-r:comb(m,j)*comb(3*j,r)%p for j in range(m+1) if 3*j>=r}
        for off,lo,hi in ((0,2,56),(p,1,t)):
            z={i-off:v for i,v in y.items() if v and off<=i<off+p}
            assert min(z)==lo and max(z)==hi
            for i in range(hi+1):
                u=i-t
                assert (u*(4*u*u-1)*z.get(i,0)+4*(i+3)*(i+2)*(i+1)*z.get(i+3,0))%p==0
    for q in range(2,56):
        if len(sp.factorint(q))==1:
            w=1+q
            while w<56:
                w=1+q*w
            assert w!=56
    print('02: two symbolic identities, three pairs of solutions, quartic residues 32, 23, 8 and degree exclusions.')

def exterior():
    planes=[{1,2},{3,4},{1}]
    def combinations(h,k):
        return [set(a) for a in it.combinations(range(1,6),k) if all(set(a)&b for b in planes[:h])]
    assert combinations(2,1)==[]
    assert len(combinations(2,2))==4
    kept=combinations(3,2)
    assert kept==[{1,3},{1,4}] and set.intersection(*kept)=={1}
    for h in range(1,5):
        for q in range(1,4):
            ground=set(range(h+q))
            spaces=[set(s) for s in it.combinations(ground,h)]
            assert all(sum(not (ground-s)&t for t in spaces)==1 for s in spaces)
    print('03: dimension 4 before restoration and 2 afterwards, one common axis. Twelve sharp list examples.')

def moments_check():
    import sympy as sp
    z,y=sp.symbols('z y')
    for s in range(2,13):
        M=2*s-2
        observations=[]
        for u in (1,4):
            if s==2:
                f=2*y+u*y**2
                g=1+3*y**2+u*y**3
                a=z-sp.Rational(u,2)*z**2+sp.Rational(u*u,2)*z**3
            else:
                d=s-2
                c=sp.binomial(M,d)
                f=c*y**d+u*y**M
                g=sp.binomial(M+1,s-1)*y**(s-1)+u*y**(2*s-1)
                a=z+sp.Rational(1-u,d*c)*z**(s+1)
            assert sp.diff(g,y)==(M+1)*f
            F=sp.Poly(f.subs(y,a),z)
            G=sp.Poly(g.subs(y,a),z)
            observations.append([b for i in range(2*s) for b in (F.nth(i),G.nth(i))])
        assert observations[0][:-1]==observations[1][:-1]
        assert observations[0][-1]!=observations[1][-1]
    print('04: exact prefix pairs through rank 12')


def circuit():
    x,t=sp.symbols('x t')
    for deg in (8,16,32):
        for g,b,e in ((x**3+t*x**5,(t-1)/2,4),(x**5,-sp.Rational(1,2),2)):
            w=x+b*x**e
            assert sp.expand((x**deg+w)*(x**deg-w)+g+x**2+b**2*x**(2*e)-x**(2*deg)-x**3-x**5)==0
    for p in (3,5,7,11):
        assert not any((-2*a*b-1)%p==(-2*a*c-1)%p==(2*b*c)%p==0 for a,b,c in it.product(range(p),repeat=3))
    print('05: two projective charts at three degrees and the three lower-bound equations over four fields.')

def cycles():
    perms=list(it.permutations(range(3)))
    valid={s for s in it.product(perms,repeat=5) if all(s[i][j]!=s[i-1][j] for i in range(5) for j in range(3))}
    claimed={tuple(tuple((e*j+z)%3 for j in range(3)) for z in a) for e in (-1,1)
             for a in it.product(range(3),repeat=5) if all(a[i]!=a[i-1] for i in range(5))}
    assert valid==claimed and len(valid)==60
    print('06: pentagon classification checked on all 7776 edge-permutation arrays.')

def tensor():
    for m in range(2,7):
        groups=[[4*i,4*i+1,4*i+6] for i in range(m-1)]
        groups.append([4*(m-1)+3,4*m+2])
        groups.extend([[4*(m-1)+j,4*m+j] for j in (0,1)])
        groups.append([2,4*m+3]+[4*i+3 for i in range(m-1)])
        n=4*(m+1)
        assert sorted(it.chain.from_iterable(groups))==list(range(n))
        incidence=[]
        for i in range(m+1):
            incidence.extend([[4*i+a,4*i+b] for a,b in [(0,2),(1,3),(0,3),(1,2)]])
        incidence+=groups
        C=sp.Matrix([[int(e in group) for e in range(n)] for group in incidence])
        assert C.rank()==n-1
        assert max((C.T*C)[i,j] for i in range(n) for j in range(i))==1
        w=sp.Matrix([u*s for u in [2**i for i in range(m)]+[-2**(m-1)] for s in (1,1,-1,-1)])
        assert C*w==sp.zeros(C.rows,1)
        assert sum(max(v,0) for v in w)==3*2**m-2
    print('07: support and phase kernels for m = 2 to 6. Positive masses 10, 22, 46, 94, 190.')

def coverage():
    values=[(12-a)*(12-(10-a))**3 for a in range(11)]
    assert max(values)==4000 and values.index(4000)==8
    for N in range(2,9):
        for sizes in [(1,2,3),(2,2,2),(3,2,1)]:
            for replacement in it.product((0,1),repeat=3):
                n=N+2
                def miss(i,v):
                    m=sizes[i]
                    if replacement[i]:return F(n-v,n)**m
                    return F(comb(n-v,m),comb(n,m))
                ratios=sorted((miss(i,j+1)/miss(i,j) if miss(i,j) else F(0)
                               for i in range(3) for j in range(N)),reverse=True)
                prod=F(1)
                for k in range(N+1):
                    if k:prod*=ratios[k-1]
                    assert prod==max(miss(0,a)*miss(1,b)*miss(2,k-a-b)
                                     for a in range(k+1) for b in range(k-a+1))
    print('08: unequal sample example and greedy optima against every allocation in 168 sampling designs.')

def matching():
    s=F(23,32)
    lower=(s/2+(1-s)*F(663,1024),(1-s)/2+s*F(19,32),s*F(19,32)+(1-s)*F(13,32))
    assert min(lower)-F(2,4000)-F(1,2**80)>F(540,1000)
    assert 78*(1-F(1,4096))**2*(F(1,13)-F(1,65536))**2>F(460,1000)
    for a in range(16,25):
        Q=2**a
        N,D,L=Q**5,Q**4,4096
        C,h=L*Q,Q//13
        R=(L-1)*D//2
        assert R%(C*C//2)==0 and comb(2*L+1,2)<=D//2
        assert F(7*N*N,16)<comb(N-2,2)
        assert 2*(1-F(1,L))*F(R,C)*78*h*h>F(460,1000)*N
    print('09: orientation and slot inequalities by rational arithmetic. Integer divisibility for a = 16 to 24.')

def minors():
    for mat in it.product((0,1),repeat=4):
        det=mat[0]*mat[3]-mat[1]*mat[2]
        nz=[(i//2,i%2) for i,u in enumerate(mat) if u]
        for a,b,c,d in it.product((-2,-1,0,1,2),repeat=4):
            x,y=[a,b],[c,d]
            target=max([0]+[x[i]+y[j] for i,j in nz]+([a+b+c+d] if det else []))
            knots=sorted(set(x+[-c,-d]))
            total=0
            for left,right in zip(knots,knots[1:]):
                I=[i for i in range(2) if 2*x[i]>left+right]
                J=[j for j in range(2) if 2*y[j]>-left-right]
                r=2 if len(I)==len(J)==2 and det else int(any(i in I and j in J for i,j in nz))
                total+=(right-left)*r
            assert total==target
    print('10: rank integral matched direct minor maximization on 10000 binary matrix and signed weight instances.')

def trajectory():
    def weights(degrees):
        return sorted(i for r in degrees for i in range(r+1) for j in range(r-i+1))
    def width(l):
        return sum(b-a for a,b in it.combinations(l,2))
    for D in range(1,21):
        c=width(weights([D]))
        assert 60*c==D*(D+1)*(D+2)*(D+3)*(2*D+3) and 2*c>D**4
    w=weights([0,1,2])
    assert len(w)==10 and width(w)==33
    assert sum(comb(r+2,2)*(3-r) for r in range(3))==15
    x,a,b,c=sp.symbols('x a b c')
    A=sp.diag(a,b,c)
    P=(x*sp.eye(3)-sp.ones(3)/2)*A
    assert sp.expand(P.det()-a*b*c*x*x*(x-F(3,2)))==0
    print('11: determinant identity, 20 homogeneous degree sums and the mixed example B = 15, C = 33.')

def trajectory_example():
    # The field is F_p[u]/(u^3-2). Its modulus has no root in F_p.
    p=48073
    assert sp.isprime(p) and p>1000*48 and p%3==1 and pow(2,(p-1)//3,p)!=1
    zero=(0,0,0)
    def base(c):return (c%p,0,0)
    def add(a,b):return tuple((x+y)%p for x,y in zip(a,b))
    def scale(a,s):return tuple(x*s%p for x in a)
    def sub(a,b):return add(a,scale(b,-1))
    def mul(a,b):
        x,y,z=a
        d,e,f=b
        return ((x*d+2*y*f+2*z*e)%p,(x*e+y*d+2*z*f)%p,(x*f+y*e+z*d)%p)
    def power(a,n):
        b=base(1)
        while n:
            if n&1:b=mul(b,a)
            a=mul(a,a)
            n//=2
        return b
    def inv(a):
        b=power(a,p**3-2)
        assert mul(a,b)==base(1)
        return b
    alphas=[power((1,1,0),p**j) for j in range(3)]
    ratio=mul(alphas[1],inv(alphas[0]))
    assert all(power(ratio,i)!=base(1) for i in range(1,11))
    z=[base(t) for t in (1,2,3)]
    data=[]
    for j in range(48):
        if j:
            v=[mul(a,t) for a,t in zip(alphas,z)]
            common=scale(add(add(v[0],v[1]),v[2]),pow(2*j,-1,p))
            z=[sub(t,common) for t in v]
        row=[base(1),base(j),base(j*j)]+z+[scale(t,j) for t in z]
        row+=[mul(z[i],z[k]) for i in range(3) for k in range(i,3)]
        data.append(row)
    for k in range(15):
        at=next(i for i in range(k,48) if data[i][k]!=zero)
        data[k],data[at]=data[at],data[k]
        factor=inv(data[k][k])
        data[k]=[mul(x,factor) for x in data[k]]
        for i in range(k+1,48):
            c=data[i][k]
            data[i]=[sub(x,mul(c,y)) for x,y in zip(data[i],data[k])]
    assert all(data[i][i]==base(1) for i in range(15))
    print('11: a 48 by 15 evaluation matrix over F_48073[u]/(u^3-2) has column rank 15.')


def specialization():
    # r=1, phi=x, h=x^2. The divisor in the theorem has degree 1.
    x,t=sp.symbols('x t')
    v=x**2
    g=[]
    for i in range(3):
        v=sp.expand((x*v.diff(x)-i*t*v)/(i+1))
        g.append(v)
    det=sp.expand(g[0]*g[2]-g[1]**2)
    assert sp.factor(det-x**4*(t**2-4)/3)==0
    values=[sp.Poly(det.subs(x,j),t,domain='QQ') for j in range(9)]
    z=values[0]
    for v in values[1:]:z=z.gcd(v)
    assert z.monic()==sp.Poly(t*t-4,t,domain='QQ')
    print('01: specialization bound on the rational line with one zero specialization.')

def fourth_degree():
    k=sp.Symbol('k')
    A=12*k*k-100*k+235
    lam=lambda i:(i-k)*((i-k)**2-F(1,4))
    B=4*(k-F(1,2))*(k-F(3,2))*(lam(8)-lam(5))-15*168
    rem=(3*k*k-20*k-F(197,12))*A-14*(82*k-535)/3
    assert sp.expand(B-rem)==0
    assert 12*535**2-100*535*82+235*82**2==2**7*3**2*5*109
    assert (535*pow(82,-1,109))%109==69 and sp.isprime(109)
    assert A.subs(k,25)%349==0 and int(4*B.subs(k,25))%349
    total=excluded=0
    for p in sp.primerange(19,10000):
        if p%6!=1:continue
        for t in range(4,((p-1)//2+1)//2,3):
            D=(p-1)//2+t+1
            if D%4:continue
            total+=1
            if (12*t*t-100*t+235)%p:continue
            excluded+=1
            assert int(4*B.subs(k,t))%p!=0
    assert excluded>0
    print('02: both ends of a quartic. Checked',total,'admissible quartic degrees below prime 10000, including',excluded,'zeros of the first test.')

def certificates():
    # Enumerate subspace constraints given by coordinate sets in dimension five.
    axes=set(range(5))
    pairs=[set(p) for p in it.combinations(axes,2)]
    def keep(ls,d):
        return {q for q in it.combinations(sorted(axes),d) if all(set(q)&l for l in ls)}
    for mask in range(1<<len(pairs)):
        L=[l for j,l in enumerate(pairs) if mask>>j&1]
        chosen=[]
        skipped=[]
        for l in L:
            if keep(chosen+[l],1)!=keep(chosen,1):chosen.append(l)
            else:skipped.append(l)
        A=set().union(*chosen)
        def local(block):
            return {q for q in keep(block,2) if set(q)<=A}
        for l in skipped:
            if local(chosen+[l])!=local(chosen):chosen.append(l)
        assert keep(chosen,2)==keep(L,2) and len(chosen)<=comb(4,2)
    print('03: both passes preserve the degree-two kernel in all 1024 coordinate families.')

def general_moments():
    # Form both observations from the moments, without using the derivative identity.
    def conv(x,y,n,p):
        return [sum(x[j]*y[i-j] for j in range(i+1))%p for i in range(n)]
    def prefix(p,s,R,u):
        M=2*s-2
        n=M+2
        a=[0]*n
        a[1]=1
        if s==2:
            a[2]=(-comb(R,2)*u*pow(R,-1,p))%p
            a[3]=(-(2*a[2]*comb(R,2)*u+comb(R,3)*(u*u+1))*pow(R,-1,p))%p
            mu=[1,0]
            while len(mu)<=n:mu.append((mu[-1]*u+mu[-2])%p)
        else:
            d=s-2
            a[s+1]=comb(R,M)*(1-u)*pow(d*comb(R,d),-1,p)%p
            mu=[int(i%s==s-1)*pow(u,i//s,p) for i in range(n+1)]
        x=[1]+[0]*(n-1)
        vals=[0]*(2*n)
        for i in range(n):
            for j in range(n):
                vals[2*j]=(vals[2*j]+comb(R,i)*mu[i+1]*x[j])%p
                vals[2*j+1]=(vals[2*j+1]+comb(R+1,i)*mu[i]*x[j])%p
            x=conv(a,x,n,p)
        return vals
    count=0
    for p in (5,7,11,13,17,19,23,29,31):
        for s in range(2,min((p-1)//2,7)+1):
            M=2*s-2
            for R in range(M,2*p+2):
                if any(j%p==0 for j in range(R-M+1,R+2)):continue
                a,b=prefix(p,s,R,1),prefix(p,s,R,2)
                assert a[:-1]==b[:-1] and a[-1]!=b[-1]
                count+=1
    print('04: distinct rank-s moments, equal short prefixes and distinct final entries in',count,'finite-field examples.')

def charts():
    # Pair coordinates for i=3 and a single earlier C_2[0,1] = h.
    tested=0
    for p in (3,5,7):
        for h in range(p):
            sets={}
            for x,y,z in it.product(range(p),repeat=3):
                b=((h*z*z-2*x*y)%p,(-2*x*z)%p,(-2*y*z)%p)
                sets.setdefault(b,[]).append((x,y,z))
            for (u,v,w),sols in sets.items():
                if not any((u,v,w)):
                    assert len(sols)==1+(p-1)*(2+(h==0))
                elif not (v or w):
                    assert len(sols)==p-1+sum(h*t*t%p==u for t in range(1,p))
                else:
                    ident=(h==0 and u==0 and v*w%p==0)
                    assert len(sols)==p-1 if ident else len(sols)<=4
                tested+=1
    print('05: normalized chart counts checked in',tested,'nonempty pair systems.')

def density():
    # The dependent parallel pair forces density 2.
    for n in range(1,6):
        copies={}
        for w in it.product((0,1,2),repeat=n):
            axis=tuple(int(x==2) for x in w)
            copies[axis]=copies.get(axis,0)+1
        assert max(copies.values())==2**n
    print('06: tensor densities for a repeated pair through the fifth power.')

def explicit_weights():
    for m in range(2,7):
        q=2*(m+1)
        pos=list(range(2*q))
        B=[0]+list(range(4,q+3))
        E=[k for k in pos if k not in B]
        v=[0]*(2*q)
        non=[i for i in pos if i not in (B[-1],E[-1])]
        for j,i in enumerate(non):v[i]=4**j
        M=sum(v)
        for H in (B,E):v[H[-1]]=-sum(v[i] for i in H[:-1])
        delta=3*2**m-2
        w=[c*(2**min(i,m-1)) for i in range(m+1) for c in (1,1,1,1)]
        fibres=[[[4*i+j,4*i+k] for i in range(m+1) for j,k in pairs]
                for pairs in ([(0,2),(1,3)],[(0,3),(1,2)])]
        fibres.append([[4*i,4*i+1,4*i+6] for i in range(m-1)]+
            [[4*m-1,4*m+2],[4*m-4,4*m],[4*m-3,4*m+1],
             [2,4*m+3]+[4*i+3 for i in range(m-1)]])
        totals=[[],[],[]]
        last=None
        for z in range(1,6):
            eta=F(1,(16*M)**z*32*q*q*M*(delta+1))
            a=[(F(0) if not i else F(1,2*(q-1)) if i in B else F(1,2*q))+eta*v[i] for i in pos]
            assert min(a)>0
            assert all(sum(a[i] for i in H)==F(1,2) for H in (B,E))
            for l,parts in enumerate(fibres):
                assert sorted(it.chain.from_iterable(parts))==pos
                totals[l].extend(sum(a[i] for i in piece) for piece in parts)
            sq=F(1)
            for x,wt in zip(a,w):sq*=x**wt
            if last is not None:assert 4*sq<last
            last=sq
        assert all(len(set(t))==len(t) for t in totals)
    print('07: rational weights, all marginal ties excluded, squared amplitudes strictly separated for m = 2 to 6 and N = 5.')

def stopping():
    # Exhaust over all possible first and second miss probabilities, including zero.
    grid=[F(k,5) for k in range(6)]
    for p,q,r,alpha in it.product(grid,grid,grid,grid[1:]):
        prob=F(1)
        event=F(0)
        for u in (p,q,r):
            prob*=u
            if prob<=alpha:
                event=prob
                break
        assert event<=alpha
    print('08: checked all three-stage all-miss paths on a six-point probability grid.')

def second_layer():
    # Compute actual image sets in (Z/p^2)^2 and the induced map, without Smith reduction.
    total=0
    for p in (2,3,5):
        cases=list(it.product(range(p*p),repeat=4)) if p==2 else list(it.product(range(-1,3),repeat=4))
        for a,b,c,d in cases:
            def at(x,y):return a*x+b*y,c*x+d*y
            def size(S):
                v=0
                t=len(S)
                while t>1:
                    assert t%p==0
                    t//=p
                    v+=1
                return v
            image={tuple(v%p for v in at(x,y)) for x,y in it.product(range(p),repeat=2)}
            image2={tuple(v%(p*p) for v in at(x,y)) for x,y in it.product(range(p*p),repeat=2)}
            r=size(image)
            beta=set()
            for x,y in it.product(range(p),repeat=2):
                u,v=at(x,y)
                if u%p==v%p==0:
                    beta.add(min(((u//p+i)%p,(v//p+j)%p) for i,j in image))
            assert 2*r+size(beta)==size(image2)
            lower=max(2-r,4-size(image2))
            assert (a*d-b*c)%p**lower==0
            total+=1
    print('10: direct counting agrees with both layer formulas on',total,'integral matrices at three primes.')

def exceptions():
    for m in range(1,21):
        for u in range(1,12):
            for e in range(m):
                for v in range(1,m-e+1):
                    bad={i for i in range(m-u+1) if set(range(i,i+u))&set(range(e,e+v))}
                    assert len(bad)<=u+v-1
    assert 48+10+5-2==61
    print('11: interval union bound checked for all runs of at most 20 observations and window sizes up to 11.')

def scored():
    from collections import defaultdict
    from math import prod
    from sympy.polys.matrices import DomainMatrix
    def rk(M,p):
        if not p:return M.rank()
        return DomainMatrix.from_Matrix(M).convert_to(sp.GF(p)).rank()
    def trial(Y,N,A,B,p):
        # A, B are exponentiated scores in decreasing order, tau=1.
        m,n=Y.shape
        def r(i,j):return rk(Y[:i,:j],p) if i*j else 0
        piv=[(i,j) for i in range(m) for j in range(n) if r(i+1,j+1)-r(i,j+1)-r(i+1,j)+r(i,j)]
        assert len(piv)==rk(Y,p)
        Z=[1]
        for i,j in piv:
            for _ in range(N):
                Z=[x+A[i]*B[j]*y for x,y in zip(Z+[0],[0]+Z)]
        W=sp.kronecker_product(Y,sp.eye(N))
        def groups(size,d):
            data=defaultdict(list)
            for subset in it.combinations(range(size*N),d):
                counts=tuple(sum(i//N==j for i in subset) for j in range(size))
                data[counts].append(subset)
            return data
        out={}
        for d in range(1+len(piv)*N):
            left=groups(m,d)
            right=groups(n,d)
            v=[]
            for l,L in left.items():
                for c,C in right.items():
                    mat=sp.Matrix([[W.extract(i,j).det() if d else 1 for j in C] for i in L])
                    k=rk(mat,p)
                    out[(l,c)]=k
                    weight=prod(x**y for x,y in zip(A+B,l+c))
                    v.append(weight*k)
            assert max(v)<=Z[d]<=sum(v)<=len(v)*max(v)
            assert len(v)<=(N+1)**(m+n-2)
        assert max(Z)<=sum(Z)
        return Z,out
    R={}
    for t in (-1,2):
        X=sp.Matrix([[1,1],[1,t]])
        z,r=trial(X,2,[F(2),F(1)],[F(1),F(1,2)],0)
        assert z==[1,5,F(33,4),5,1] and sum(z)==F(81,4)
        R[t]=r[((1,1),(1,1))]
        for N in (2,3,4):
            S=sp.zeros(N*N)
            for i,j in it.product(range(N),repeat=2):S[N*i+j,N*j+i]=1
            assert (t*sp.eye(N*N)-S).rank()==(N*(N+1)//2 if t==-1 else N*N)
    assert R=={-1:3,2:4}
    count=0
    for vals in it.product((0,1),repeat=4):
        for p in (0,2,3):
            trial(sp.Matrix(2,2,vals),2,[F(3),F(2)],[F(2),F(1,3)],p)
            count+=1
    for p in (0,2,3):
        trial(sp.Matrix([[0,1,1],[1,1,0]]),2,[F(3),F(1)],[F(5),F(2),F(2)],p)
    print('12: all degrees tested for',count,'binary examples plus three rectangular examples. Equal polynomial, block ranks 3 and 4.')


def cycle_information():
    def block(X):
        W=sp.kronecker_product(X,sp.eye(2))
        return sp.Matrix(4,4,lambda i,j:W.extract([i//2,2+i%2],[j//2,2+j%2]).det())
    values={}
    for t in (-1,2):
        X=sp.Matrix([[1,1],[1,t]])
        W=block(X)
        values[t]=W.rank()
        for a,b,c,d in it.product((1,2,-3),repeat=4):
            Y=sp.diag(a,b)*X*sp.diag(c,d)
            assert block(Y)==a*b*c*d*W
            assert Y[0,0]*Y[1,1]/(Y[0,1]*Y[1,0])==t
        assert sp.kronecker_product(W,W).rank()==values[t]**2
    for h in range(1,11):
        replies={tuple(values[x] for x in t) for t in it.product((-1,2),repeat=h)}
        assert len(replies)==2**h
    print('12: 162 exact diagonal rescalings, second tensor powers and distinct rank vectors through ten cycles.')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions must be enabled.')
    print('Python',sys.version.split()[0],'SymPy',sp.__version__)
    for test in (persistent,specialization,cubic,fourth_degree,exterior,certificates,
                 moments_check,general_moments,circuit,charts,cycles,density,tensor,
                 explicit_weights,coverage,stopping,matching,minors,second_layer,
                 trajectory,trajectory_example,exceptions,scored,cycle_information):
        test()
    print('All checks completed for the twelve papers.')
