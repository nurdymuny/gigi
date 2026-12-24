/* Exploratory, UNREGISTERED escape-vs-margin experiments for fixed-endpoint barriers (3-CNF).
   Literal code 2*v+neg; literal true iff x[v]!=neg.  V(x) = number of violated clauses.
   Families:
     random  alpha        : m=round(alpha n) uniform clauses, distinct vars, fair signs
     xorsat  gamma        : m_eq=round(gamma n) random 3-XOR equations, planted RHS, each as 4 clauses
     expander L / prism L : equality triples (6 clauses) at each vertex of a cubic graph, n=3L edge-variables
   Modes:
     relink    : two endpoint solutions; smallest peak p (doubling grid) for which a peak-p solution-hopping
                 path is found (an explicit path, so an UPPER bound on the discrete bottleneck B_F)
     spectrum  : Hamming distances from a reference solution to solutions found from perturbed starts
     anatomy   : peak-1 repair chains from singly supported variables; counts breaks of clauses that had
                 >=2 true literals at the reference solution (the "two-true-literal" interference)       */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>

static uint64_t rs;
static inline uint64_t rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline double urand(void){ return (rnd()>>11)*(1.0/9007199254740992.0); }
static inline int rint_(int k){ return (int)(rnd()%(uint64_t)k); }

int n,m,*cl,*occ_start,*occ;
static void build_occ(void){
  int L=2*n; occ_start=calloc(L+1,sizeof(int)); occ=malloc(3*(size_t)m*sizeof(int));
  for(int c=0;c<m;c++) for(int j=0;j<3;j++) occ_start[cl[3*c+j]+1]++;
  for(int i=0;i<L;i++) occ_start[i+1]+=occ_start[i];
  int *fill=calloc(L,sizeof(int));
  for(int c=0;c<m;c++) for(int j=0;j<3;j++){int l=cl[3*c+j]; occ[occ_start[l]+fill[l]++]=c;}
  free(fill);
}
static inline int littrue(const int *x,int l){ return x[l>>1]!=(l&1); }
static void triple(int *a,int *b,int *d){ *a=rint_(n); do *b=rint_(n); while(*b==*a); do *d=rint_(n); while(*d==*a||*d==*b); }

static void gen_random(double alpha){
  m=(int)llround(alpha*n); cl=malloc(3*(size_t)m*sizeof(int));
  for(int c=0;c<m;c++){ int a,b,d; triple(&a,&b,&d);
    cl[3*c]=2*a+rint_(2); cl[3*c+1]=2*b+rint_(2); cl[3*c+2]=2*d+rint_(2);} build_occ();
}
/* clause false exactly at assignment (va,vb,vc): literal on a is negative iff va=1 */
static int addc; static void forbid(int a,int b,int d,int va,int vb,int vc){
  cl[3*addc]=2*a+va; cl[3*addc+1]=2*b+vb; cl[3*addc+2]=2*d+vc; addc++; }

/* ---- XORSAT: equations stored for GF(2) elimination ---- */
int meq,*eqv,*eqb;
static void gen_xorsat(double gamma,int *xs){
  meq=(int)llround(gamma*n); eqv=malloc(3*meq*sizeof(int)); eqb=malloc(meq*sizeof(int));
  for(int v=0;v<n;v++) xs[v]=rint_(2);
  m=4*meq; cl=malloc(3*(size_t)m*sizeof(int)); addc=0;
  for(int e=0;e<meq;e++){ int a,b,d; triple(&a,&b,&d); eqv[3*e]=a; eqv[3*e+1]=b; eqv[3*e+2]=d;
    int beta=xs[a]^xs[b]^xs[d]; eqb[e]=beta;
    for(int t=0;t<8;t++){ int va=t&1,vb=(t>>1)&1,vc=(t>>2)&1; if((va^vb^vc)!=beta) forbid(a,b,d,va,vb,vc);} }
  build_occ();
}
/* uniformly random solution of the XOR system (dense GF(2) elimination) */
static void xorsat_random_solution(int *out){
  int W=(n+1+63)/64; uint64_t *M=calloc((size_t)meq*W,8);
  for(int e=0;e<meq;e++){ for(int j=0;j<3;j++){int v=eqv[3*e+j]; M[(size_t)e*W+v/64]^=1ULL<<(v%64);} if(eqb[e]) M[(size_t)e*W+n/64]|=1ULL<<(n%64); }
  int *pivcol=malloc(meq*sizeof(int)),r=0; char *ispiv=calloc(n,1);
  for(int col=0;col<n && r<meq;col++){
    int pr=-1; for(int i=r;i<meq;i++) if(M[(size_t)i*W+col/64]>>(col%64)&1){pr=i;break;}
    if(pr<0) continue;
    if(pr!=r) for(int w=0;w<W;w++){uint64_t t=M[(size_t)r*W+w];M[(size_t)r*W+w]=M[(size_t)pr*W+w];M[(size_t)pr*W+w]=t;}
    for(int i=0;i<meq;i++) if(i!=r && (M[(size_t)i*W+col/64]>>(col%64)&1)) for(int w=0;w<W;w++) M[(size_t)i*W+w]^=M[(size_t)r*W+w];
    pivcol[r]=col; ispiv[col]=1; r++; }
  for(int v=0;v<n;v++) out[v]= ispiv[v]?0:rint_(2);
  for(int i=0;i<r;i++){ int col=pivcol[i]; int val=(M[(size_t)i*W+n/64]>>(n%64))&1;
    for(int v=0;v<n;v++) if(v!=col && !ispiv[v] && (M[(size_t)i*W+v/64]>>(v%64)&1)) val^=out[v];
    out[col]=val; }
  free(M); free(pivcol); free(ispiv);
}
/* ---- equality-triple graphs: vertex -> 3 incident edge variables ---- */
static void eq_from_incidence(int nv,const int *inc){
  m=6*nv; cl=malloc(3*(size_t)m*sizeof(int)); addc=0;
  for(int u=0;u<nv;u++){ int a=inc[3*u],b=inc[3*u+1],d=inc[3*u+2];
    for(int t=1;t<7;t++) forbid(a,b,d,t&1,(t>>1)&1,(t>>2)&1); }
  build_occ();
}
static void gen_expander(int L){ /* three random perfect matchings on 2L vertices */
  int nv=2*L; n=3*L; int *inc=malloc(3*nv*sizeof(int)),*perm=malloc(nv*sizeof(int)),e=0;
  for(int k=0;k<3;k++){ for(int i=0;i<nv;i++) perm[i]=i; for(int i=nv-1;i>0;i--){int j=rint_(i+1),t=perm[i];perm[i]=perm[j];perm[j]=t;}
    for(int i=0;i<nv;i+=2){ inc[3*perm[i]+k]=e; inc[3*perm[i+1]+k]=e; e++; } }
  eq_from_incidence(nv,inc); free(inc); free(perm);
}
static void gen_prism(int L){ /* C_L x K_2: rung j, top (j,j+1), bottom (j,j+1) */
  int nv=2*L; n=3*L; int *inc=malloc(3*nv*sizeof(int));
  for(int j=0;j<L;j++){ int rung=3*j,top=3*j+1,bot=3*j+2,topm=3*((j+L-1)%L)+1,botm=3*((j+L-1)%L)+2;
    inc[3*j]=rung; inc[3*j+1]=top; inc[3*j+2]=topm; inc[3*(L+j)]=rung; inc[3*(L+j)+1]=bot; inc[3*(L+j)+2]=botm; }
  eq_from_incidence(nv,inc); free(inc);
}

/* ---- incremental state ---- */
int *nt,*unsat,*upos,nun;
static void un_add(int c){ upos[c]=nun; unsat[nun++]=c; }
static void un_del(int c){ int p=upos[c],last=unsat[--nun]; unsat[p]=last; upos[last]=p; upos[c]=-1; }
static void flipv(int *x,int v){
  int tl=2*v+(x[v]?0:1),fl=tl^1; x[v]^=1;
  for(int i=occ_start[fl];i<occ_start[fl+1];i++){int c=occ[i]; if(nt[c]++==0) un_del(c);}
  for(int i=occ_start[tl];i<occ_start[tl+1];i++){int c=occ[i]; if(--nt[c]==0) un_add(c);}
}
static void init_state(const int *x){
  nun=0; for(int c=0;c<m;c++){ int k=0; for(int j=0;j<3;j++) k+=littrue(x,cl[3*c+j]); nt[c]=k; upos[c]=-1; if(!k) un_add(c);} }
static inline int breakv(const int *x,int v){ int tl=2*v+(x[v]?0:1),b=0;
  for(int i=occ_start[tl];i<occ_start[tl+1];i++) if(nt[occ[i]]==1) b++; return b; }
static inline int makev(const int *x,int v){ int fl=2*v+(x[v]?1:0),k=0;
  for(int i=occ_start[fl];i<occ_start[fl+1];i++) if(nt[occ[i]]==0) k++; return k; }
static long long probsat_from(int *x,long long maxflips){ /* x = start assignment */
  const double cb=2.06,eps=0.9; double tab[64]; for(int b=0;b<64;b++) tab[b]=pow(eps+b,-cb);
  init_state(x); long long f=0;
  while(nun>0 && f<maxflips){ int c=unsat[rint_(nun)]; double w[3],s=0; int vs[3];
    for(int j=0;j<3;j++){ vs[j]=cl[3*c+j]>>1; int b=breakv(x,vs[j]); w[j]=tab[b<63?b:63]; s+=w[j]; }
    double r=urand()*s; int j=0; while(j<2 && r>=w[j]){ r-=w[j]; j++; }
    flipv(x,vs[j]); f++; }
  return nun==0? f : -1;
}
static int solve_random_start(int *x,long long budget){ for(int v=0;v<n;v++) x[v]=rint_(2); return probsat_from(x,budget)>=0; }
static int dist(const int *a,const int *b){ int d=0; for(int v=0;v<n;v++) d+=(a[v]!=b[v]); return d; }
static int viol(const int *x){ int V=0; for(int c=0;c<m;c++){ int k=0; for(int j=0;j<3;j++) k+=littrue(x,cl[3*c+j]); V+=(k==0);} return V; }

#define TOG(v) do{ int _v=(v); if(inD[_v]){ int _p=Dp[_v],_l=D[--nd]; D[_p]=_l; Dp[_l]=_p; Dp[_v]=-1; inD[_v]=0; } \
                    else { Dp[_v]=nd; D[nd++]=_v; inD[_v]=1; } }while(0)
/* ---- relink: hop between solutions toward tau; every intermediate state has V<=p ---- */
static int relink(const int *sig,const int *tau,int p,long long max_att,long long stall,int *mind_out,long long *hops_out,int *peak_out){
  int *x=malloc(n*sizeof(int)); memcpy(x,sig,n*sizeof(int)); init_state(x);
  int *inD=calloc(n,sizeof(int)),*D=malloc(n*sizeof(int)),*Dp=malloc(n*sizeof(int)),nd=0;
  for(int v=0;v<n;v++){ Dp[v]=-1; if(x[v]!=tau[v]){ Dp[v]=nd; D[nd++]=v; inD[v]=1; } }
  int *stk=malloc((size_t)(64+20*p+4)*sizeof(int)); int Lmax=40+12*p;
  int mind=nd,peak=0; long long hops=0,since=0;
  for(long long a=0;a<max_att && nd>0 && since<stall;a++,since++){
    int d0=nd,i=D[rint_(nd)];
    if(breakv(x,i)>p) continue;
    int sp=0,ok=1,last=i,steps=0; flipv(x,i); TOG(i); stk[sp++]=i; if(nun>peak) peak=nun;
    while(nun>0){
      if(++steps>Lmax){ ok=0; break; }
      int best=-1,bval=1<<30,btow=-1,cnt=0; int rc=-1,rv=0;
      for(int q=0;q<nun;q++){ int c=unsat[q];
        for(int j=0;j<3;j++){ int u=cl[3*c+j]>>1; if(u==i||u==last) continue;
          int val=nun-makev(x,u)+breakv(x,u); if(val>p) continue; int tow=inD[u]; cnt++;
          if(rint_(cnt)==0){ rc=u; rv=val; }
          if(val<bval||(val==bval&&tow>btow)||(val==bval&&tow==btow&&rint_(2))){ bval=val; best=u; btow=tow; } } }
      if(best<0){ ok=0; break; }
      int u=best; if(urand()<0.15){ u=rc; bval=rv; }
      flipv(x,u); TOG(u); stk[sp++]=u; last=u; if(nun>peak) peak=nun;
    }
    if(ok && nun==0){ int dd=nd-d0;
      if(dd<0 || (dd==0 && urand()<0.5) || (dd>0 && urand()<exp(-1.5*dd))){ hops++; if(nd<mind){ mind=nd; since=0; } continue; } }
    while(sp>0){ int u=stk[--sp]; flipv(x,u); TOG(u); }
  }
  int reached=(nd==0 && nun==0 && dist(x,tau)==0);
  *mind_out=mind; *hops_out=hops; *peak_out=peak;
  free(x); free(inD); free(D); free(Dp); free(stk); return reached;
}


/* ---- greedy sweep toward tau: every step flips the cheapest disagreeing variable; optional strictly
        improving detours (flip a variable of a violated clause that agrees with tau, if it lowers V). The walk is
        explicit, so its peak is an UPPER bound on B_F(sig,tau). ---- */
static int greedy(const int *sig,const int *tau,int detour,int *steps_out){
  int *x=malloc(n*sizeof(int)); memcpy(x,sig,n*sizeof(int)); init_state(x);
  int *inD=calloc(n,sizeof(int)),*D=malloc(n*sizeof(int)),*Dp=malloc(n*sizeof(int)),nd=0; long long *tabu=calloc(n,sizeof(long long));
  for(int v=0;v<n;v++){ Dp[v]=-1; if(x[v]!=tau[v]){ Dp[v]=nd; D[nd++]=v; inD[v]=1; } }
  int peak=0; long long st=0,cap=8LL*n+100;
  while(nd>0 && st<cap){ st++;
    int best=-1,bval=1<<30,cnt=0;
    for(int k=0;k<nd;k++){ int v=D[k]; int val=nun-makev(x,v)+breakv(x,v);
      if(val<bval){ bval=val; best=v; cnt=1; } else if(val==bval && rint_(++cnt)==0) best=v; }
    if(detour && nun>0){ for(int q=0;q<nun;q++){ int c=unsat[q]; for(int j=0;j<3;j++){ int u=cl[3*c+j]>>1; if(inD[u]||tabu[u]>st) continue;
        int val=nun-makev(x,u)+breakv(x,u); if(val<nun && val<bval){ bval=val; best=u; } } } }
    if(!inD[best]) tabu[best]=st+n/4+10;
    flipv(x,best); TOG(best); if(nun>peak) peak=nun; }
  int ok=(nd==0); *steps_out=(int)st; free(x); free(inD); free(D); free(Dp); free(tabu); return ok?peak:-1;
}


/* ---- sub-formula by true-literal count at sig: keep clause c iff mask bit t_sig(c) is set ---- */
int m_all,*cl_all;
static void select_sub(const int *sig,int mask){
  if(!cl_all){ m_all=m; cl_all=malloc(3*(size_t)m*sizeof(int)); memcpy(cl_all,cl,3*(size_t)m*sizeof(int)); }
  int k=0; for(int c=0;c<m_all;c++){ int t=0; for(int j=0;j<3;j++) t+=littrue(sig,cl_all[3*c+j]);
    if(mask>>t&1){ memcpy(cl+3*k,cl_all+3*c,3*sizeof(int)); k++; } }
  m=k; free(occ_start); free(occ); build_occ();
}


/* ---- XORSAT peeling basis path: tau-sig = sum of peeling-basis kernel vectors; flip them one at a time,
        each by a greedy min-V monotone order inside its support. Explicit path => upper bound on B_F. ---- */
static int xor_basis_path(const int *sig,const int *tau,int *maxw_out,int *nbasis_out,int *core_out){
  int *deg=calloc(n,sizeof(int)),*rem=calloc(meq,sizeof(int)),*piv=malloc(meq*sizeof(int)),*order=malloc(meq*sizeof(int)),no=0;
  int *vstart=calloc(n+1,sizeof(int)),*vocc=malloc(3*meq*sizeof(int)),*fill=calloc(n,sizeof(int));
  for(int e=0;e<meq;e++) for(int j=0;j<3;j++){ deg[eqv[3*e+j]]++; vstart[eqv[3*e+j]+1]++; }
  for(int v=0;v<n;v++) vstart[v+1]+=vstart[v];
  for(int e=0;e<meq;e++) for(int j=0;j<3;j++){ int v=eqv[3*e+j]; vocc[vstart[v]+fill[v]++]=e; }
  int *q=malloc(n*sizeof(int)),qh=0,qt=0; char *ispiv=calloc(n,1);
  for(int v=0;v<n;v++) if(deg[v]==1) q[qt++]=v;
  while(qh<qt){ int v=q[qh++]; if(deg[v]!=1) continue; int e=-1;
    for(int i=vstart[v];i<vstart[v+1];i++) if(!rem[vocc[i]]){ e=vocc[i]; break; }
    if(e<0) continue; rem[e]=1; piv[e]=v; ispiv[v]=1; order[no++]=e;
    for(int j=0;j<3;j++){ int u=eqv[3*e+j]; deg[u]--; if(u!=v && deg[u]==1){ if(qt<n) q[qt++]=u; } } }
  int core=meq-no; *core_out=core;
  if(core>0){ free(deg);free(rem);free(piv);free(order);free(vstart);free(vocc);free(fill);free(q);free(ispiv); return -1; }
  int *x=malloc(n*sizeof(int)); memcpy(x,sig,n*sizeof(int)); init_state(x);
  int *val=calloc(n,sizeof(int)),*supp=malloc(n*sizeof(int)),*inS=calloc(n,sizeof(int)); int peak=0,maxw=0,nb=0;
  for(int f=0;f<n;f++){ if(ispiv[f] || sig[f]==tau[f]) continue;   /* free variable with coefficient 1 */
    memset(val,0,n*sizeof(int)); val[f]=1;
    for(int k=no-1;k>=0;k--){ int e=order[k],p=piv[e],s=0; for(int j=0;j<3;j++){ int u=eqv[3*e+j]; if(u!=p) s^=val[u]; } val[p]=s; }
    int w=0; for(int v=0;v<n;v++) if(val[v]){ supp[w++]=v; inS[v]=1; }
    if(w>maxw) maxw=w; nb++;
    int left=w;                                   /* greedy order inside the support */
    while(left>0){ int best=-1,bv=1<<30,cnt=0;
      for(int k=0;k<w;k++){ int v=supp[k]; if(!inS[v]) continue; int vv=nun-makev(x,v)+breakv(x,v);
        if(vv<bv){ bv=vv; best=v; cnt=1; } else if(vv==bv && rint_(++cnt)==0) best=v; }
      flipv(x,best); inS[best]=0; left--; if(nun>peak) peak=nun; }
    if(nun!=0){ printf("basis vector not a kernel vector?!\n"); }
  }
  int ok=(dist(x,tau)==0 && nun==0); *maxw_out=maxw; *nbasis_out=nb;
  free(deg);free(rem);free(piv);free(order);free(vstart);free(vocc);free(fill);free(q);free(ispiv);free(x);free(val);free(supp);free(inS);
  return ok?peak:-2;
}


/* ---- closure path: grow the flip set X inside C=supp(sig xor tau) by whole support-closures, so X is closed
        under sig's support implications after every macro-move. Supports are taken from the FULL formula at sig;
        violations are measured in whatever (sub)formula is loaded. Macro-greedy: try K seeds, keep the cheapest. ---- */
int ns,*sst,*sj,*sl,*scount;   /* per-variable support lists: supports of i are (i; sj[k], sl[k]) for k in [sst[i],sst[i+1]) */
static void build_supports(const int *sig){
  int *cnt=calloc(n+1,sizeof(int)); ns=0;
  for(int c=0;c<m_all;c++){ int t=0,w=-1; for(int j=0;j<3;j++) if(littrue(sig,cl_all[3*c+j])){t++; w=cl_all[3*c+j]>>1;} if(t==1){cnt[w+1]++; ns++;} }
  sst=calloc(n+1,sizeof(int)); for(int v=0;v<n;v++) sst[v+1]=sst[v]+cnt[v+1];
  sj=malloc(ns*sizeof(int)); sl=malloc(ns*sizeof(int)); int *f=calloc(n,sizeof(int)); scount=calloc(n,sizeof(int));
  for(int c=0;c<m_all;c++){ int t=0,w=-1,o[2],k=0; for(int j=0;j<3;j++){ int L=cl_all[3*c+j]; if(littrue(sig,L)){t++; w=L>>1;} }
    if(t!=1) continue; for(int j=0;j<3;j++){ int v=cl_all[3*c+j]>>1; if(v!=w) o[k++]=v; }
    int p=sst[w]+f[w]++; sj[p]=o[0]; sl[p]=o[1]; scount[w]++; }
  free(cnt); free(f);
}
static int closure(int i,const char *inX,const char *inC,char *inY,int *Y){
  int ny=0,qh=0; Y[ny++]=i; inY[i]=1;
  while(qh<ny){ int u=Y[qh++];
    for(int k=sst[u];k<sst[u+1];k++){ int j=sj[k],l=sl[k];
      if(inX[j]||inX[l]||inY[j]||inY[l]) continue;
      int h; if(inC[j]&&inC[l]) h=(scount[j]<scount[l])?j:(scount[l]<scount[j])?l:(rint_(2)?j:l); else h=inC[j]?j:l;
      inY[h]=1; Y[ny++]=h; } }
  return ny;
}
static int flip_set_greedy(int *x,int *Y,int ny,char *done,int *peak){ /* flip all of Y in min-V order; returns final V */
  for(int k=0;k<ny;k++) done[Y[k]]=0;
  for(int left=ny;left>0;left--){ int best=-1,bv=1<<30,cnt=0;
    for(int k=0;k<ny;k++){ int v=Y[k]; if(done[v]) continue; int vv=nun-makev(x,v)+breakv(x,v);
      if(vv<bv){bv=vv;best=v;cnt=1;} else if(vv==bv && rint_(++cnt)==0) best=v; }
    flipv(x,best); done[best]=1; if(nun>*peak) *peak=nun; }
  return nun;
}
static int closure_path(const int *sig,const int *tau,int K,int *macro_out){
  int *x=malloc(n*sizeof(int)); memcpy(x,sig,n*sizeof(int)); init_state(x);
  char *inX=calloc(n,1),*inC=calloc(n,1),*inY=calloc(n,1),*done=calloc(n,1); int *Y=malloc(n*sizeof(int)),*best=malloc(n*sizeof(int)),*cand=malloc(n*sizeof(int));
  int nc=0; for(int v=0;v<n;v++) if(sig[v]!=tau[v]){ inC[v]=1; cand[nc++]=v; }
  int peak=0,macro=0;
  while(1){ int left=0; for(int k=0;k<nc;k++) if(!inX[cand[k]]) cand[left++]=cand[k]; nc=left; if(nc==0) break;
    int bscore=1<<30,bny=0;
    for(int t=0;t<K;t++){ int i=cand[rint_(nc)]; int ny=closure(i,inX,inC,inY,Y);
      int pk=0,fv=flip_set_greedy(x,Y,ny,done,&pk);                 /* trial */
      for(int k=ny-1;k>=0;k--) flipv(x,Y[k]);                         /* undo (any order restores state) */
      for(int k=0;k<ny;k++) inY[Y[k]]=0;
      int score=(pk>fv?pk:fv)*4*n+fv;
      if(score<bscore){ bscore=score; bny=ny; memcpy(best,Y,ny*sizeof(int)); } }
    flip_set_greedy(x,best,bny,done,&peak); for(int k=0;k<bny;k++) inX[best[k]]=1; macro++; }
  int ok=(dist(x,tau)==0 && nun==0); *macro_out=macro;
  free(x);free(inX);free(inC);free(inY);free(done);free(Y);free(best);free(cand);
  return ok?peak:-1;
}


/* ---- whitening-order walk sig -> complement -> tau. Lemma: if sig's whitening core is empty this walk never
        violates a clause with exactly one true literal at sig. Counts violations by class t_sig along the walk. ---- */
static int whiten_order(const int *sig,const char *allowed,int *ord){ /* ord: whitening order of allowed vars; returns length */
  /* protect[i] = # supports of i (both heads allowed) whose heads are both still non-white */
  int *prot=calloc(n,sizeof(int)),*q=malloc(n*sizeof(int)),qh=0,qt=0,no=0; char *white=calloc(n,1);
  /* head -> supports where it is a head: reuse sst/sj/sl by scanning; build reverse index */
  int *hc=calloc(n+1,sizeof(int)); for(int i=0;i<n;i++) if(allowed[i]) for(int k=sst[i];k<sst[i+1];k++) if(allowed[sj[k]]&&allowed[sl[k]]){ hc[sj[k]+1]++; hc[sl[k]+1]++; prot[i]++; }
  for(int v=0;v<n;v++) hc[v+1]+=hc[v]; int *hl=malloc((hc[n]+1)*sizeof(int)),*f=calloc(n,sizeof(int));
  for(int i=0;i<n;i++) if(allowed[i]) for(int k=sst[i];k<sst[i+1];k++) if(allowed[sj[k]]&&allowed[sl[k]]){ hl[hc[sj[k]]+f[sj[k]]++]=k; hl[hc[sl[k]]+f[sl[k]]++]=k; }
  int *owner=malloc(ns*sizeof(int)); for(int i=0;i<n;i++) for(int k=sst[i];k<sst[i+1];k++) owner[k]=i;
  char *dead=calloc(ns,1);
  for(int v=0;v<n;v++) if(allowed[v] && prot[v]==0){ q[qt++]=v; white[v]=1; }
  while(qh<qt){ int u=q[qh++]; ord[no++]=u;
    for(int p=hc[u];p<hc[u+1];p++){ int k=hl[p]; if(dead[k]) continue; dead[k]=1; int i=owner[k];
      if(!white[i] && --prot[i]==0){ white[i]=1; q[qt++]=i; } } }
  free(prot);free(q);free(white);free(hc);free(hl);free(f);free(owner);free(dead); return no;
}
static void whitening_walk(const int *sig,const int *tau){
  int *tcl=malloc(m*sizeof(int)); for(int c=0;c<m;c++){ int t=0; for(int j=0;j<3;j++) t+=littrue(sig,cl[3*c+j]); tcl[c]=t; }
  char *all=malloc(n); memset(all,1,n); int *ord=malloc(n*sizeof(int)); int len=whiten_order(sig,all,ord);
  printf("whitening of sig: %d of %d variables whitened (core size %d)\n",len,n,n-len);
  if(len<n){ printf("core nonempty: lemma does not apply\n"); return; }
  char *outC=malloc(n); for(int v=0;v<n;v++) outC[v]=(sig[v]==tau[v]); int *ord2=malloc(n*sizeof(int)); int len2=whiten_order(sig,outC,ord2);
  int nout=0; for(int v=0;v<n;v++) nout+=outC[v];
  printf("restricted whitening of the %d variables where sig=tau: %d whitened\n",nout,len2);
  int *x=malloc(n*sizeof(int)); memcpy(x,sig,n*sizeof(int)); init_state(x);
  int pk[4]={0},cur[4]; long long steps=0;
  #define MEAS() do{ cur[0]=cur[1]=cur[2]=cur[3]=0; for(int q=0;q<nun;q++) cur[tcl[unsat[q]]]++; for(int t=1;t<4;t++) if(cur[t]>pk[t]) pk[t]=cur[t]; if(nun>pk[0]) pk[0]=nun; }while(0)
  for(int k=0;k<n;k++){ flipv(x,ord[k]); steps++; MEAS(); }
  int Vbar=nun;
  for(int k=len2-1;k>=0;k--){ flipv(x,ord2[k]); steps++; MEAS(); }
  printf("walk: %lld flips, reaches tau=%s, V(complement)=%d\n",steps,dist(x,tau)==0&&nun==0?"yes":"NO",Vbar);
  printf("RESULT whitening-walk n=%d peak violations by class at sig: t1=%d t2=%d t3=%d total=%d (%.4f n)\n",n,pk[1],pk[2],pk[3],pk[0],pk[0]/(double)n);
}


/* ---- fixed-distance focused search: min V(x) found with Hamming distance exactly dd from sig (UPPER bound on the
        shell minimum h(dd) for T=[n]). Moves: fix a violated clause by a flip, then compensate the distance with the
        cheapest of K sampled flips on the other side. ---- */
static int fixdist(const int *sig,int dd,long long moves,int K){
  int *x=malloc(n*sizeof(int)); memcpy(x,sig,n*sizeof(int));
  int *inD=calloc(n,sizeof(int)),*D=malloc(n*sizeof(int)),*Dp=malloc(n*sizeof(int)),nd=0; for(int v=0;v<n;v++) Dp[v]=-1;
  int *A=malloc(n*sizeof(int)),*Ap=malloc(n*sizeof(int)),na=0;     /* agreement set list */
  for(int v=0;v<n;v++){ Ap[v]=na; A[na++]=v; }
  #define TOGA(v) do{ int _v=(v); if(inD[_v]){ int _p=Dp[_v],_l=D[--nd]; D[_p]=_l; Dp[_l]=_p; Dp[_v]=-1; inD[_v]=0; Ap[_v]=na; A[na++]=_v; } \
     else { int _p=Ap[_v],_l=A[--na]; A[_p]=_l; Ap[_l]=_p; Ap[_v]=-1; Dp[_v]=nd; D[nd++]=_v; inD[_v]=1; } }while(0)
  init_state(x);
  while(nd<dd){ int v=A[rint_(na)]; flipv(x,v); TOGA(v); }
  int best=nun;
  for(long long t=0;t<moves && best>0;t++){
    if(nun==0){ best=0; break; }
    int c=unsat[rint_(nun)],u;
    if(urand()<0.3) u=cl[3*c+rint_(3)]>>1;
    else { int bv=1<<30; u=-1; for(int j=0;j<3;j++){ int w=cl[3*c+j]>>1; int val=breakv(x,w); if(val<bv||(val==bv&&rint_(2))){bv=val;u=w;} } }
    int wasD=inD[u]; flipv(x,u); TOGA(u);
    int bvv=1<<30,bw=-1;
    for(int k=0;k<K;k++){ int w= wasD ? A[rint_(na)] : D[rint_(nd)]; if(w==u) continue; int val=nun-makev(x,w)+breakv(x,w); if(val<bvv){bvv=val;bw=w;} }
    if(bw<0){ flipv(x,u); TOGA(u); continue; }
    flipv(x,bw); TOGA(bw);
    if(nd==dd && nun<best) best=nun;
  }
  free(x);free(inD);free(D);free(Dp);free(A);free(Ap); return best;
}


/* ---- face geometry for 'How Wide Is a Way Out?' ----
   safe direction at x: occurs, supports no clause at x, lies in no failed clause; a safe SET is also co-clause free.
   For an edge x -> x^v the candidates must also avoid v and every variable sharing a clause with v.            */
static int *nbmark; static int nbstamp=1;
static void safe_cand(const int *x, char *cand, int pivot){
  for(int i=0;i<n;i++){ int deg=(occ_start[2*i+2]-occ_start[2*i]); cand[i]=(deg>0 && breakv(x,i)==0); }
  for(int q=0;q<nun;q++){ int c=unsat[q]; for(int j=0;j<3;j++) cand[cl[3*c+j]>>1]=0; }
  if(pivot>=0){ cand[pivot]=0; for(int s=0;s<2;s++) for(int t=occ_start[2*pivot+s];t<occ_start[2*pivot+s+1];t++){ int c=occ[t]; for(int j=0;j<3;j++) cand[cl[3*c+j]>>1]=0; } }
}
static int greedy_mis(const char *cand,const int *order,int no,char *inset,char *blocked){
  memset(inset,0,n); memset(blocked,0,n); int sz=0;
  for(int k=0;k<no;k++){ int i=order[k]; if(!cand[i]||blocked[i]) continue; inset[i]=1; sz++; blocked[i]=1;
    for(int s=0;s<2;s++) for(int t=occ_start[2*i+s];t<occ_start[2*i+s+1];t++){ int c=occ[t]; for(int j=0;j<3;j++) blocked[cl[3*c+j]>>1]=1; } }
  return sz;
}
static void shuffle(int *a,int k){ for(int i=k-1;i>0;i--){ int j=rint_(i+1),t=a[i]; a[i]=a[j]; a[j]=t; } }
static int cmpcnt_key[1]; static int *g_cnt;
static int cmp_by_cnt(const void *a,const void *b){ int x=*(const int*)a,y=*(const int*)b; return g_cnt[x]-g_cnt[y]; }
/* largest r: r members of A=I\J with fewest neighbours in B=J\I, and r members of B avoiding all of them */
static int balanced_handoff(const char *I,const char *J,long long *crosspairs){
  int *A=malloc(n*sizeof(int)),na=0,nb=0; char *inB=calloc(n,1); g_cnt=calloc(n,sizeof(int));
  for(int i=0;i<n;i++){ if(I[i]&&!J[i]) A[na++]=i; if(J[i]&&!I[i]){ inB[i]=1; nb++; } }
  long long cp=0;
  for(int k=0;k<na;k++){ int a=A[k]; nbstamp++;
    for(int s=0;s<2;s++) for(int t=occ_start[2*a+s];t<occ_start[2*a+s+1];t++){ int c=occ[t]; for(int j=0;j<3;j++){ int b=cl[3*c+j]>>1; if(inB[b]){ cp++; if(nbmark[b]!=nbstamp){ nbmark[b]=nbstamp; g_cnt[a]++; } } } } }
  qsort(A,na,sizeof(int),cmp_by_cnt);
  char *cov=calloc(n,1); int covered=0,best=0;
  for(int r=1;r<=na;r++){ int a=A[r-1];
    for(int s=0;s<2;s++) for(int t=occ_start[2*a+s];t<occ_start[2*a+s+1];t++){ int c=occ[t]; for(int j=0;j<3;j++){ int b=cl[3*c+j]>>1; if(inB[b]&&!cov[b]){ cov[b]=1; covered++; } } }
    if(nb-covered>=r) best=r; else break; }
  *crosspairs=cp; free(A); free(inB); free(g_cnt); free(cov); return best;
}
/* greedy sweep that records its flip sequence (monotone version of greedy()) */
static int greedy_record(const int *sig,const int *tau,int *seq,int *len){
  int *x=malloc(n*sizeof(int)); memcpy(x,sig,n*sizeof(int)); init_state(x);
  int *D=malloc(n*sizeof(int)),nd=0,peak=0; for(int v=0;v<n;v++) if(x[v]!=tau[v]) D[nd++]=v;
  *len=0;
  while(nd>0){ int bk=-1,bv=1<<30,cnt=0;
    for(int k=0;k<nd;k++){ int v=D[k]; int val=nun-makev(x,v)+breakv(x,v); if(val<bv){bv=val;bk=k;cnt=1;} else if(val==bv&&rint_(++cnt)==0) bk=k; }
    int v=D[bk]; flipv(x,v); seq[(*len)++]=v; D[bk]=D[--nd]; if(nun>peak) peak=nun; }
  free(x); free(D); return peak;
}
static void faces_report(const int *sig,const int *tau){
  char *cand=malloc(n),*I=malloc(n),*J=malloc(n),*J2=malloc(n),*blk=malloc(n); int *ord=malloc(n*sizeof(int)),no=0;
  nbmark=calloc(n,sizeof(int));
  int *x=malloc(n*sizeof(int)); memcpy(x,sig,n*sizeof(int)); init_state(x);
  safe_cand(x,cand,-1); int ncand=0; for(int i=0;i<n;i++) ncand+=cand[i];
  for(int i=0;i<n;i++) ord[no++]=i;
  shuffle(ord,no); int sI=greedy_mis(cand,ord,no,I,blk);
  shuffle(ord,no); int sJ=greedy_mis(cand,ord,no,J,blk);
  int ov=0; for(int i=0;i<n;i++) ov+=(I[i]&&J[i]);
  /* J2: as far from I as possible: non-I candidates first */
  int *o2=malloc(n*sizeof(int)),k2=0; for(int i=0;i<n;i++) if(!I[i]) o2[k2++]=i; shuffle(o2,k2); int kk=k2; for(int i=0;i<n;i++) if(I[i]) o2[k2++]=i; shuffle(o2+kk,k2-kk);
  int sJ2=greedy_mis(cand,o2,k2,J2,blk); int ov2=0; for(int i=0;i<n;i++) ov2+=(I[i]&&J2[i]);
  long long cp; int rb=balanced_handoff(I,J2,&cp);
  printf("solution: free-and-occurring %d (%.4fn) | greedy safe sets %d, %d (%.4fn) overlap %d | far set %d overlap %d | balanced handoff r_eff=%d (%.4fn), handoff face %d+%d+%d | cross pairs %lld (%.4fn)\n",
    ncand,ncand/(double)n,sI,sJ,sI/(double)n,ov,sJ2,ov2,rb,rb/(double)n,ov2,rb,rb,cp,cp/(double)n);
  /* along a greedy low walk sig -> tau: common safe dimension of each edge (one greedy order per edge) */
  int *seq=malloc(n*sizeof(int)),len; int pk=greedy_record(sig,tau,seq,&len);
  memcpy(x,sig,n*sizeof(int)); init_state(x);
  int mn=1<<30,step=0; long long sum=0; int *dims=malloc(len*sizeof(int));
  for(int s=0;s<len;s++){ int v=seq[s]; safe_cand(x,cand,v); shuffle(ord,no); int d=greedy_mis(cand,ord,no,I,blk); dims[step++]=d; if(d<mn) mn=d; sum+=d; flipv(x,v); }
  int *srt=malloc(step*sizeof(int)); memcpy(srt,dims,step*sizeof(int)); for(int i=1;i<step;i++){ int t=srt[i],j=i-1; while(j>=0&&srt[j]>t){ srt[j+1]=srt[j]; j--; } srt[j+1]=t; }
  printf("walk: %d edges, peak V=%d (%.4fn) | common edge-safe dimension min %d (%.4fn) median %d (%.4fn) mean %.1f\n",
    step,pk,pk/(double)n,mn,mn/(double)n,srt[step/2],srt[step/2]/(double)n,sum/(double)step);
}


/* ---- auxiliary core of a disagreement set (Wang-Yin-Yu-Zhang, Definition 8.3), relative to solution x ----
   U_x = unforced (no support); H: v -> w if a clause forcing v (v its unique true literal) contains w != v.
   C exceptional under W: all x-true variables of C lie in U_x u W, and all 3 variables of C lie in U_x u W.
   W_aux: largest K in W such that every v in K \ W3 has an incoming edge from K in H[W] (peel indegree-0 non-W3). */
static void auxcore(const int *x,const int *y,int *nW,int *nW3,int *naux,int *nU){
  init_state(x);
  char *U=calloc(n,1),*inW=calloc(n,1),*W3=calloc(n,1),*alive=calloc(n,1);
  for(int i=0;i<n;i++) U[i]=(breakv(x,i)==0);
  int w=0,u=0; for(int i=0;i<n;i++){ u+=U[i]; if(x[i]!=y[i]&&!U[i]){ inW[i]=1; w++; } }
  for(int c=0;c<m;c++){ int ok=1,cnt=0; for(int j=0;j<3;j++){ int L=cl[3*c+j],v=L>>1; int in=(U[v]||inW[v]); cnt+=in; if(littrue(x,L)&&!in) ok=0; }
    if(ok&&cnt==3) for(int j=0;j<3;j++){ int v=cl[3*c+j]>>1; if(inW[v]) W3[v]=1; } }
  /* indegree within alive set: count edges u->v with u alive, u in W, v in W, from clauses forcing u */
  int *indeg=calloc(n,sizeof(int));
  for(int c=0;c<m;c++){ if(nt[c]!=1) continue; int f=-1; for(int j=0;j<3;j++) if(littrue(x,cl[3*c+j])) f=cl[3*c+j]>>1;
    if(!inW[f]) continue; for(int j=0;j<3;j++){ int v=cl[3*c+j]>>1; if(v!=f&&inW[v]) indeg[v]++; } }
  int *q=malloc(n*sizeof(int)),qh=0,qt=0,alivecnt=0,w3=0;
  for(int i=0;i<n;i++) if(inW[i]){ alive[i]=1; alivecnt++; w3+=W3[i]; if(!W3[i]&&indeg[i]==0) q[qt++]=i; }
  while(qh<qt){ int v=q[qh++]; if(!alive[v]) continue; alive[v]=0; alivecnt--;
    /* removing v deletes its outgoing edges v->t for supports of v */
    for(int s=0;s<2;s++) for(int t=occ_start[2*v+s];t<occ_start[2*v+s+1];t++){ int c=occ[t]; if(nt[c]!=1) continue;
      int f=-1; for(int j=0;j<3;j++) if(littrue(x,cl[3*c+j])) f=cl[3*c+j]>>1; if(f!=v) continue;
      for(int j=0;j<3;j++){ int z=cl[3*c+j]>>1; if(z!=v&&inW[z]&&alive[z]){ if(--indeg[z]==0&&!W3[z]) q[qt++]=z; } } } }
  *nW=w; *nW3=w3; *naux=alivecnt; *nU=u;
  free(U);free(inW);free(W3);free(alive);free(indeg);free(q);
}


/* variants of the auxiliary core: mode 0 = no exceptional set (support cycles only);
   mode 1 = refined exceptional set: clauses with >=2 x-true literals whose THREE variables all differ between x and y
   (the Horn clauses the target y actually uses; trimming one of their x-false variables could expose them). */
static int auxcore_variant(const int *x,const int *y,int mode,int *nW3){
  init_state(x);
  char *U=calloc(n,1),*inW=calloc(n,1),*W3=calloc(n,1),*alive=calloc(n,1);
  for(int i=0;i<n;i++) U[i]=(breakv(x,i)==0);
  for(int i=0;i<n;i++) if(x[i]!=y[i]&&!U[i]) inW[i]=1;
  if(mode==1) for(int c=0;c<m;c++){ int t=0,all=1; for(int j=0;j<3;j++){ int L=cl[3*c+j],v=L>>1; t+=littrue(x,L); if(x[v]==y[v]) all=0; }
      if(t>=2&&all) for(int j=0;j<3;j++){ int v=cl[3*c+j]>>1; if(inW[v]) W3[v]=1; } }
  int *indeg=calloc(n,sizeof(int));
  for(int c=0;c<m;c++){ if(nt[c]!=1) continue; int f=-1; for(int j=0;j<3;j++) if(littrue(x,cl[3*c+j])) f=cl[3*c+j]>>1;
    if(!inW[f]) continue; for(int j=0;j<3;j++){ int v=cl[3*c+j]>>1; if(v!=f&&inW[v]) indeg[v]++; } }
  int *q=malloc(n*sizeof(int)),qh=0,qt=0,alivecnt=0,w3=0;
  for(int i=0;i<n;i++) if(inW[i]){ alive[i]=1; alivecnt++; w3+=W3[i]; if(!W3[i]&&indeg[i]==0) q[qt++]=i; }
  while(qh<qt){ int v=q[qh++]; if(!alive[v]) continue; alive[v]=0; alivecnt--;
    for(int s=0;s<2;s++) for(int t=occ_start[2*v+s];t<occ_start[2*v+s+1];t++){ int c=occ[t]; if(nt[c]!=1) continue;
      int f=-1; for(int j=0;j<3;j++) if(littrue(x,cl[3*c+j])) f=cl[3*c+j]>>1; if(f!=v) continue;
      for(int j=0;j<3;j++){ int z=cl[3*c+j]>>1; if(z!=v&&inW[z]&&alive[z]){ if(--indeg[z]==0&&!W3[z]) q[qt++]=z; } } } }
  *nW3=w3; free(U);free(inW);free(W3);free(alive);free(indeg);free(q); return alivecnt;
}


/* ---- witness census: for a solution y relative to reference x, the forced disagreement set W=Delta(x,y)\U_x,
   its sources in H[W] (no u in W has a support containing v), and how many sources lie outside the coarse
   (WYYZ Def. 8.3) and refined exceptional sets.  A solution y whose W has few non-exempt sources is a zero-energy
   witness candidate at scale |W|. ---- */
static void witness_stats(const int *x,const int *y,int *nW,int *nB,int *src_all,int *src_coarse,int *src_ref,int *w3c,int *w3r){
  init_state(x);
  char *U=calloc(n,1),*inW=calloc(n,1),*C3=calloc(n,1),*R3=calloc(n,1),*hasin=calloc(n,1);
  for(int i=0;i<n;i++) U[i]=(breakv(x,i)==0);
  int w=0,b=0; for(int i=0;i<n;i++) if(x[i]!=y[i]){ if(U[i]) b++; else { inW[i]=1; w++; } }
  for(int c=0;c<m;c++){ int okc=1,cnt=0,t=0,all=1;
    for(int j=0;j<3;j++){ int L=cl[3*c+j],v=L>>1; int in=(U[v]||inW[v]); cnt+=in; int tr=littrue(x,L); t+=tr; if(tr&&!in) okc=0; if(x[v]==y[v]) all=0; }
    if(okc&&cnt==3) for(int j=0;j<3;j++){ int v=cl[3*c+j]>>1; if(inW[v]) C3[v]=1; }
    if(t>=2&&all) for(int j=0;j<3;j++){ int v=cl[3*c+j]>>1; if(inW[v]) R3[v]=1; } }
  for(int c=0;c<m;c++){ if(nt[c]!=1) continue; int f=-1; for(int j=0;j<3;j++) if(littrue(x,cl[3*c+j])) f=cl[3*c+j]>>1;
    if(!inW[f]) continue; for(int j=0;j<3;j++){ int v=cl[3*c+j]>>1; if(v!=f&&inW[v]) hasin[v]=1; } }
  int sa=0,sc=0,sr=0,a=0,r=0; for(int i=0;i<n;i++) if(inW[i]){ a+=C3[i]; r+=R3[i]; if(!hasin[i]){ sa++; if(!C3[i]) sc++; if(!R3[i]) sr++; } }
  *nW=w; *nB=b; *src_all=sa; *src_coarse=sc; *src_ref=sr; *w3c=a; *w3r=r;
  free(U);free(inW);free(C3);free(R3);free(hasin);
}
static void witness_census(const int *x,long long budget,int reps){
  double fs[]={0.005,0.01,0.02,0.04,0.07,0.1,0.15,0.2,0.3,0.4,0.5}; int *y=malloc(n*sizeof(int));
  for(int k=0;k<11;k++) for(int r=0;r<reps;r++){
    memcpy(y,x,n*sizeof(int)); int nf=(int)(fs[k]*n); for(int t=0;t<nf;t++){ int v=rint_(n); y[v]^=1; }
    if(probsat_from(y,budget)<0) continue;
    int d=dist(x,y); if(d==0) continue;
    int nW,nB,sa,sc,sr,a,rr; witness_stats(x,y,&nW,&nB,&sa,&sc,&sr,&a,&rr);
    printf("W f=%.3f d=%.4f |W|=%.4f |B|=%.4f sources/W=%.4f outside-coarse/W=%.4f outside-refined/W=%.4f coarseW3/W=%.3f refinedW3/W=%.3f\n",
      fs[k],d/(double)n,nW/(double)n,nB/(double)n,nW?sa/(double)nW:0,nW?sc/(double)nW:0,nW?sr/(double)nW:0,nW?a/(double)nW:0,nW?rr/(double)nW:0);
    fflush(stdout); }
}
static void gen_planted_fam(double alpha,int *xs){
  m=(int)llround(alpha*n); cl=malloc(3*(size_t)m*sizeof(int));
  for(int v=0;v<n;v++) xs[v]=rint_(2);
  for(int c=0;c<m;c++){ int a,b,d; triple(&a,&b,&d); int vs[3]={a,b,d},ng[3];
    do{ for(int j=0;j<3;j++) ng[j]=rint_(2);} while((xs[a]!=ng[0])+(xs[b]!=ng[1])+(xs[d]!=ng[2])==0);
    for(int j=0;j<3;j++) cl[3*c+j]=2*vs[j]+ng[j]; } build_occ();
}


/* ---- rotation growth. Relative to a fixed solution x: E(x xor F) = #(x-forcing clauses of flipped v with no flipped
   other variable) + #(x-t2 clauses with both true variables flipped, false variable not) + #(x-t3 clauses all flipped).
   Grow F by directed cycles of x's forcing digraph plus their repair closure; flip each addition in min-V order. ---- */
static int *fstart,*flist,*nt_x; static char *forcedx,*inF; static int *Qa,qa;
static void build_forcing(const int *x){
  init_state(x); nt_x=malloc(m*sizeof(int)); memcpy(nt_x,nt,m*sizeof(int));
  forcedx=calloc(n,1); int *cnt=calloc(n+1,sizeof(int));
  for(int c=0;c<m;c++) if(nt_x[c]==1){ int f=-1; for(int j=0;j<3;j++) if(littrue(x,cl[3*c+j])) f=cl[3*c+j]>>1; cnt[f+1]++; forcedx[f]=1; }
  fstart=calloc(n+1,sizeof(int)); for(int v=0;v<n;v++) fstart[v+1]=fstart[v]+cnt[v+1];
  flist=malloc((fstart[n]+1)*sizeof(int)); int *fill=calloc(n,sizeof(int));
  for(int c=0;c<m;c++) if(nt_x[c]==1){ int f=-1; for(int j=0;j<3;j++) if(littrue(x,cl[3*c+j])) f=cl[3*c+j]>>1; flist[fstart[f]+fill[f]++]=c; }
  free(cnt); free(fill);
}

static int *wdep; static int wd_rounds;
static void whiten_depth(void){ /* AND-OR repair depth at x: 0 = unforced; v gets depth t when every clause forcing v has an
                                   other variable of depth < t. Unreached (frozen) variables keep depth INT_MAX. */
  wdep=malloc(n*sizeof(int)); for(int v=0;v<n;v++) wdep[v]=forcedx[v]?0x3fffffff:0;
  int *nw=malloc(n*sizeof(int)),nn; wd_rounds=0;
  for(int r=1;r<100000;r++){ nn=0;
    for(int v=0;v<n;v++){ if(wdep[v]<0x3fffffff) continue; int ok=1;
      for(int k=fstart[v];k<fstart[v+1]&&ok;k++){ int c=flist[k],good=0; for(int j=0;j<3;j++){ int o=cl[3*c+j]>>1; if(o!=v&&wdep[o]<r) good=1; } if(!good) ok=0; }
      if(ok) nw[nn++]=v; }
    if(nn==0) break; for(int k=0;k<nn;k++) wdep[nw[k]]=r; wd_rounds=r; }
  free(nw);
}
static int guided=0;
static inline void push_f(int u){ if(!inF[u]){ inF[u]=1; Qa[qa++]=u; } }
/* close the vertices Qa[from..qa) relative to x; returns t3 defects, or -1 if more than limit vertices were added */
static int close_from(const int *x,int from,int limit){
  int defects=0;
  for(int h=from;h<qa;h++){ if(qa-from>limit) return -1; int u=Qa[h];
    if(forcedx[u]) for(int k=fstart[u];k<fstart[u+1];k++){ int c=flist[k],o[2],q=0,rep=0;
        for(int j=0;j<3;j++){ int v=cl[3*c+j]>>1; if(v!=u){ o[q++]=v; if(inF[v]) rep=1; } }
        if(rep) continue;
        int a=!forcedx[o[0]],b=!forcedx[o[1]],pick;
        if(guided){ pick=(wdep[o[0]]<wdep[o[1]])?o[0]:(wdep[o[1]]<wdep[o[0]])?o[1]:o[rint_(2)]; }
        else if(a&&b) pick=o[rint_(2)]; else if(a) pick=o[0]; else if(b) pick=o[1];
        else { int ca=fstart[o[0]+1]-fstart[o[0]],cb=fstart[o[1]+1]-fstart[o[1]]; pick=(ca<cb)?o[0]:(cb<ca)?o[1]:o[rint_(2)]; }
        push_f(pick); }
    int tl=2*u+(x[u]?0:1);
    for(int t=occ_start[tl];t<occ_start[tl+1];t++){ int c=occ[t];
      if(nt_x[c]==2){ int u2=-1,w=-1; for(int j=0;j<3;j++){ int L=cl[3*c+j],v=L>>1; if(v==u) continue; if(littrue(x,L)) u2=v; else w=v; }
        if(inF[u2]&&!inF[w]) push_f(w); }
      else if(nt_x[c]==3){ int all=1; for(int j=0;j<3;j++) if(!inF[cl[3*c+j]>>1]) all=0; if(all) defects++; } } }
  return defects;
}
static int find_cycle(int *cyc,int maxlen,int *walk,int *pos){
  int v=-1; for(int t=0;t<200000;t++){ int w=rint_(n); if(forcedx[w]&&!inF[w]){ v=w; break; } } if(v<0) return 0;
  int len=0; walk[len]=v; pos[v]=len++; int got=0;
  while(len<maxlen){ int nxt=-1;
    for(int tr=0;tr<12&&nxt<0;tr++){ int nf=fstart[v+1]-fstart[v]; int c=flist[fstart[v]+rint_(nf)]; int j=rint_(3),w=cl[3*c+j]>>1;
      if(w!=v&&forcedx[w]&&!inF[w]) nxt=w; }
    if(nxt<0) break;
    if(pos[nxt]>=0){ int st=pos[nxt]; got=len-st; for(int k=0;k<got;k++) cyc[k]=walk[st+k]; break; }
    pos[nxt]=len; walk[len++]=nxt; v=nxt; }
  for(int k=0;k<len;k++) pos[walk[k]]=-1;
  return got;
}
/* Horn core of F relative to x: largest K in F where every vertex lies in a clause forcing another K-vertex,
   or is the x-false variable of a t2 clause whose two x-true variables are in K. */
static int horn_core(const int *x,const char *F,int *nforced){
  int *sup=calloc(n,sizeof(int)); char *alive=calloc(n,1); int *q=malloc(n*sizeof(int)),qh=0,qt=0,cnt=0;
  for(int v=0;v<n;v++) if(F[v]){ alive[v]=1; cnt++; }
  for(int c=0;c<m;c++){ if(nt_x[c]==1){ int f=-1; for(int j=0;j<3;j++) if(littrue(x,cl[3*c+j])) f=cl[3*c+j]>>1;
        if(!F[f]) continue; for(int j=0;j<3;j++){ int v=cl[3*c+j]>>1; if(v!=f&&F[v]) sup[v]++; } }
    else if(nt_x[c]==2){ int all=1,w=-1; for(int j=0;j<3;j++){ int L=cl[3*c+j],v=L>>1; if(!littrue(x,L)) w=v; else if(!F[v]) all=0; }
        if(all&&F[w]) sup[w]++; } }
  for(int v=0;v<n;v++) if(alive[v]&&sup[v]==0) q[qt++]=v;
  while(qh<qt){ int u=q[qh++]; if(!alive[u]) continue; alive[u]=0; cnt--;
    if(forcedx[u]) for(int k=fstart[u];k<fstart[u+1];k++){ int c=flist[k];
        for(int j=0;j<3;j++){ int v=cl[3*c+j]>>1; if(v!=u&&alive[v]&&--sup[v]==0) q[qt++]=v; } }
    int tl=2*u+(x[u]?0:1);
    for(int t=occ_start[tl];t<occ_start[tl+1];t++){ int c=occ[t]; if(nt_x[c]!=2) continue; int u2=-1,w=-1;
      for(int j=0;j<3;j++){ int L=cl[3*c+j],v=L>>1; if(v==u) continue; if(littrue(x,L)) u2=v; else w=v; }
      if(alive[u2]&&alive[w]&&--sup[w]==0) q[qt++]=w; } }
  int nf=0; for(int v=0;v<n;v++) if(alive[v]&&forcedx[v]) nf++; *nforced=nf;
  free(sup);free(alive);free(q); return cnt;
}
static void rotate_grow(const int *x,double target,int limit,int maxrounds){
  build_forcing(x); inF=calloc(n,1); Qa=malloc(n*sizeof(int)); qa=0;
  int *cur=malloc(n*sizeof(int)); memcpy(cur,x,n*sizeof(int));
  int *cyc=malloc(n*sizeof(int)),*walk=malloc(n*sizeof(int)),*pos=malloc(n*sizeof(int)); char *done=calloc(n,1);
  for(int v=0;v<n;v++) pos[v]=-1;
  int nfree=0; for(int v=0;v<n;v++) nfree+=!forcedx[v];
  if(getenv("GUIDED")){ guided=1; whiten_depth(); int fro=0,mx=0; for(int v=0;v<n;v++){ if(wdep[v]>=0x3fffffff) fro++; else if(wdep[v]>mx) mx=wdep[v]; }
    printf("guided repairs: whitening rounds=%d max depth=%d frozen=%d\n",wd_rounds,mx,fro); }
  printf("rotate: forced=%.4f unforced=%.4f\n",1-nfree/(double)n,nfree/(double)n);
  { int h[12]={0}; for(int v=0;v<n;v++){ int k=fstart[v+1]-fstart[v]; h[k<11?k:11]++; }
    printf("forcing-count histogram p_k (k=0..10, 11+):"); for(int k=0;k<12;k++) printf(" %.5f",h[k]/(double)n); printf("\n");
    int t[4]={0}; for(int c=0;c<m;c++) t[nt_x[c]]++; printf("clause classes per n: t1=%.5f t2=%.5f t3=%.5f\n",t[1]/(double)n,t[2]/(double)n,t[3]/(double)n); }
  int maxpeak=0,acc=0,rej=0,nocyc=0; double nextrep=0.0025;
  for(int r=0;r<maxrounds && qa<target*n;r++){
    int L=find_cycle(cyc,n,walk,pos); if(L==0){ nocyc++; if(nocyc>2000) break; continue; }
    int from=qa; for(int k=0;k<L;k++) push_f(cyc[k]);
    int d=close_from(x,from,limit);
    if(d!=0){ if(getenv("DIAG")&&rej<40) printf("    reject: cycle=%d closure=%d reason=%s\n",L,qa-from,d<0?"size":"t3"); 
      for(int k=from;k<qa;k++) inF[Qa[k]]=0; qa=from; rej++; continue; }
    init_state(cur); int pk=0; int fv=flip_set_greedy(cur,Qa+from,qa-from,done,&pk);
    if(fv!=0){ printf("  unexpected final V=%d\n",fv); }
    if(pk>maxpeak) maxpeak=pk; acc++;
    if(qa>=nextrep*n){ int hf,hc=horn_core(x,inF,&hf); int nfF=0; for(int v=0;v<n;v++) if(inF[v]&&forcedx[v]) nfF++;
      printf("  |F|=%.4f forced=%.4f Horn core=%.4f (forced %.4f) rounds=%d acc=%d rej=%d last(cycle=%d add=%d peak=%d) maxpeak=%d viol=%d\n",
        qa/(double)n,nfF/(double)n,hc/(double)n,hf/(double)n,r+1,acc,rej,L,qa-from,pk,maxpeak,viol(cur)); fflush(stdout);
      nextrep*=1.5; } }
  int hf,hc=horn_core(x,inF,&hf);
  printf("RESULT rotate n=%d |F|=%.4f Horn=%.4f d(x,cur)=%.4f V(cur)=%d accepted=%d rejected=%d maxpeak=%d\n",n,qa/(double)n,hc/(double)n,dist(x,cur)/(double)n,viol(cur),acc,rej,maxpeak);
}


/* ---- rotation walk sig -> tau. Each macro step: re-base at the current solution cur, take the repair closure of a seed
   (single variable or forcing cycle) INSIDE D = Delta(cur,tau), including Horn heads. Inside D the closure never fails:
   tau satisfies every clause, so each forcing clause of a flipped variable has a repair in D, every Horn head is in D,
   and no t3 clause gets all three flipped. Flip the closure (reverse-BFS or min-V order), ending at a solution. ---- */
static char *inD;
static int close_in_D(const int *x,int from){
  for(int h=from;h<qa;h++){ int u=Qa[h];
    if(forcedx[u]) for(int k=fstart[u];k<fstart[u+1];k++){ int c=flist[k],o[2],q=0,rep=0;
        for(int j=0;j<3;j++){ int v=cl[3*c+j]>>1; if(v!=u){ o[q++]=v; if(inF[v]) rep=1; } }
        if(rep) continue;
        int a=inD[o[0]],b=inD[o[1]],pick=-1;
        if(a&&b){ int ua=!forcedx[o[0]],ub=!forcedx[o[1]]; pick=(ua&&!ub)?o[0]:(ub&&!ua)?o[1]:o[rint_(2)]; }
        else if(a) pick=o[0]; else if(b) pick=o[1];
        if(pick<0) return -1;  /* cannot happen when tau satisfies the formula */
        push_f(pick); }
    int tl=2*u+(x[u]?0:1);
    for(int t=occ_start[tl];t<occ_start[tl+1];t++){ int c=occ[t];
      if(nt_x[c]==2){ int u2=-1,w=-1; for(int j=0;j<3;j++){ int L=cl[3*c+j],v=L>>1; if(v==u) continue; if(littrue(x,L)) u2=v; else w=v; }
        if(inF[u2]&&!inF[w]){ if(!inD[w]) return -2; push_f(w); } }
      else if(nt_x[c]==3){ int all=1; for(int j=0;j<3;j++) if(!inF[cl[3*c+j]>>1]) all=0; if(all) return -3; } } }
  return 0;
}
static void free_forcing(void){ free(fstart); free(flist); free(nt_x); free(forcedx); }
static int find_cycle_D(int *cyc,int *walk,int *pos){
  int v=-1; for(int t=0;t<4000;t++){ int w=rint_(n); if(inD[w]&&forcedx[w]&&!inF[w]){ v=w; break; } } if(v<0) return 0;
  int len=0; walk[len]=v; pos[v]=len++; int got=0;
  while(len<n){ int nxt=-1;
    for(int tr=0;tr<12&&nxt<0;tr++){ int nf=fstart[v+1]-fstart[v]; int c=flist[fstart[v]+rint_(nf)]; int w=cl[3*c+rint_(3)]>>1;
      if(w!=v&&inD[w]&&forcedx[w]&&!inF[w]) nxt=w; }
    if(nxt<0) break;
    if(pos[nxt]>=0){ int st=pos[nxt]; got=len-st; for(int k=0;k<got;k++) cyc[k]=walk[st+k]; break; }
    pos[nxt]=len; walk[len++]=nxt; v=nxt; }
  for(int k=0;k<len;k++) pos[walk[k]]=-1;
  return got;
}
static int flip_rev_peak(int *cur,int from,int to,int apply){ /* flip Qa[to-1..from] in reverse order; return peak */
  int pk=nun; for(int k=to-1;k>=from;k--){ flipv(cur,Qa[k]); if(nun>pk) pk=nun; }
  if(!apply) for(int k=from;k<to;k++) flipv(cur,Qa[k]);
  return pk;
}
static void rotation_walk(const int *sig,const int *tau,int trials){
  int *cur=malloc(n*sizeof(int)); memcpy(cur,sig,n*sizeof(int));
  inF=calloc(n,1); inD=calloc(n,1); Qa=malloc(n*sizeof(int));
  int *cyc=malloc(n*sizeof(int)),*walk=malloc(n*sizeof(int)),*pos=malloc(n*sizeof(int)),*best=malloc(n*sizeof(int)),*cand=malloc(n*sizeof(int));
  for(int v=0;v<n;v++) pos[v]=-1;
  int maxpeak=0,steps=0,free_moves=0; double nextrep=0.9;
  int d0=dist(sig,tau);
  while(1){
    int nd=0; for(int v=0;v<n;v++){ inD[v]=(cur[v]!=tau[v]); if(inD[v]) cand[nd++]=v; }
    if(nd==0) break;
    build_forcing(cur);
    /* flat-face moves first: unforced variables of D flip at zero cost (no Horn head is created alone) */
    int fm=0; for(int k=0;k<nd;k++){ int v=cand[k]; if(!forcedx[v]){ qa=0; push_f(v); int r=close_in_D(cur,0);
        if(r==0 && qa==1){ init_state(cur); flipv(cur,v); fm++; } for(int i=0;i<qa;i++) inF[Qa[i]]=0; qa=0; if(fm) break; } }
    if(fm){ free_moves++; free_forcing(); continue; }
    init_state(cur);
    int bpk=1<<30,bsz=0;
    for(int t=0;t<trials;t++){ qa=0;
      if(t%2==0){ push_f(cand[rint_(nd)]); } else { int L=find_cycle_D(cyc,walk,pos); if(L==0){ push_f(cand[rint_(nd)]); } else for(int k=0;k<L;k++) push_f(cyc[k]); }
      int r=close_in_D(cur,0);
      if(r!=0){ printf("  closure failed r=%d (unexpected)\n",r); for(int i=0;i<qa;i++) inF[Qa[i]]=0; continue; }
      int pk=flip_rev_peak(cur,0,qa,0);
      if(pk<bpk || (pk==bpk && qa<bsz)){ bpk=pk; bsz=qa; memcpy(best,Qa,qa*sizeof(int)); }
      for(int i=0;i<qa;i++) inF[Qa[i]]=0; }
    qa=bsz; memcpy(Qa,best,bsz*sizeof(int));
    int pk=flip_rev_peak(cur,0,qa,1); if(pk>maxpeak) maxpeak=pk; steps++;
    if(nun!=0) printf("  step ended at V=%d (unexpected)\n",nun);
    int dl=dist(cur,tau);
    if(dl<=nextrep*d0){ printf("  d/d0=%.3f steps=%d free=%d last(size=%d peak=%d) maxpeak=%d (%.5fn)\n",dl/(double)d0,steps,free_moves,bsz,pk,maxpeak,maxpeak/(double)n); fflush(stdout); nextrep-=0.1; }
    free_forcing(); }
  printf("RESULT rotwalk n=%d d0=%.4f reached=%d steps=%d free_moves=%d maxpeak=%d (%.5fn)\n",n,d0/(double)n,dist(cur,tau)==0,steps,free_moves,maxpeak,maxpeak/(double)n);
}


/* ---- closure sizes inside D = Delta(sig,tau), relative to sig: for random seeds (variables and forcing cycles) ---- */
static void d_closure_stats(const int *sig,const int *tau,int trials){
  inF=calloc(n,1); inD=calloc(n,1); Qa=malloc(n*sizeof(int));
  int *cyc=malloc(n*sizeof(int)),*walk=malloc(n*sizeof(int)),*pos=malloc(n*sizeof(int)); for(int v=0;v<n;v++) pos[v]=-1;
  build_forcing(sig); int nd=0,ndf=0; int *cand=malloc(n*sizeof(int));
  for(int v=0;v<n;v++){ inD[v]=(sig[v]!=tau[v]); if(inD[v]){ cand[nd++]=v; ndf+=forcedx[v]; } }
  int hf,hc; { char *Fm=calloc(n,1); for(int v=0;v<n;v++) Fm[v]=inD[v]; hc=horn_core(sig,Fm,&hf); free(Fm); }
  printf("dclosure: |D|=%.4f forced=%.4f HornCore(D)=%.4f (forced %.4f)\n",nd/(double)n,ndf/(double)n,hc/(double)n,hf/(double)n);
  int h[11]={0},mn=1<<30,mx=0; double sum=0; int cnt=0,small=0;
  for(int t=0;t<trials;t++){ qa=0;
    if(t%2==0){ int v; do v=cand[rint_(nd)]; while(!forcedx[v]); push_f(v); }
    else { int L=find_cycle_D(cyc,walk,pos); if(L==0){ int v; do v=cand[rint_(nd)]; while(!forcedx[v]); push_f(v); } else for(int k=0;k<L;k++) push_f(cyc[k]); }
    int r=close_in_D(sig,0); if(r!=0){ printf("  closure failed r=%d\n",r); }
    int nf=0; for(int i=0;i<qa;i++) nf+=forcedx[Qa[i]];
    double fr=nf/(double)ndf; h[(int)(fr*10>9.999?10:fr*10)]++; sum+=fr; cnt++; if(qa<mn) mn=qa; if(qa>mx) mx=qa; if(fr<0.1) small++;
    for(int i=0;i<qa;i++) inF[Qa[i]]=0; }
  printf("closure/forced(D) histogram (deciles 0-0.1..0.9-1, 1):"); for(int k=0;k<11;k++) printf(" %d",h[k]);
  printf("\nRESULT dclosure n=%d trials=%d mean=%.4f min=%d max=%d below0.1=%d\n",n,cnt,sum/cnt,mn,mx,small);
}

/* ---- peak-1 chain anatomy ---- */
int *nt0; long long br_tot,br_int; int maxdep_hit;
static int dfs1(int *x,int c,int prev,int depth,int maxd){
  for(int j=0;j<3;j++){ int u=cl[3*c+j]>>1; if(u==prev) continue;
    int tl=2*u+(x[u]?0:1),b=0,c2=-1;
    for(int i=occ_start[tl];i<occ_start[tl+1];i++){ int cc=occ[i]; if(nt[cc]==1){ b++; c2=cc; br_tot++; if(nt0[cc]>=2) br_int++; } }
    if(b==0) return depth;
    if(b==1){ if(depth>=maxd){ maxdep_hit=1; continue; } flipv(x,u); int r=dfs1(x,c2,u,depth+1,maxd); flipv(x,u); if(r) return r; }
  }
  return 0;
}

static void tstats(const int *x,const char *tag){
  int t[4]={0},s0=0,s1=0; init_state(x);
  for(int c=0;c<m;c++) t[nt[c]]++;
  for(int v=0;v<n;v++){ int b=breakv(x,v); if(b==0) s0++; else if(b==1) s1++; }
  printf("%s V=%d t0=%.4f t1=%.4f t2=%.4f t3=%.4f free=%.4f single=%.4f\n",tag,nun,t[0]/(double)m,t[1]/(double)m,t[2]/(double)m,t[3]/(double)m,s0/(double)n,s1/(double)n);
}

int main(int argc,char **argv){
  if(argc<6){ fprintf(stderr,"usage: %s mode family n param seed\n",argv[0]); return 1; }
  const char *mode=argv[1],*fam=argv[2]; n=atoi(argv[3]); double par=atof(argv[4]); rs=0x9E3779B97F4A7C15ULL^(uint64_t)atoll(argv[5])*0x2545F4914F6CDD1DULL; for(int i=0;i<20;i++) rnd();
  int *sig=NULL,*tau=NULL; int planted_mode=0;
  if(!strcmp(fam,"random")) gen_random(par);
  else if(!strcmp(fam,"xorsat")){ int *xs=malloc(n*sizeof(int)); gen_xorsat(par,xs); free(xs); }
  else if(!strcmp(fam,"planted")){ int *xs=malloc(n*sizeof(int)); gen_planted_fam(par,xs); nt=malloc(m*sizeof(int)); unsat=malloc(m*sizeof(int)); upos=malloc(m*sizeof(int)); nt0=malloc(m*sizeof(int)); sig=malloc(n*sizeof(int)); tau=malloc(n*sizeof(int)); memcpy(sig,xs,n*sizeof(int)); planted_mode=1; }
  else if(!strcmp(fam,"expander")) gen_expander(n/3);
  else if(!strcmp(fam,"prism")) gen_prism(n/3);
  else { fprintf(stderr,"bad family\n"); return 1; }
  if(!planted_mode){ nt=malloc(m*sizeof(int)); unsat=malloc(m*sizeof(int)); upos=malloc(m*sizeof(int)); nt0=malloc(m*sizeof(int));
  sig=malloc(n*sizeof(int)); tau=malloc(n*sizeof(int)); }
  long long budget=(long long)(argc>6?atof(argv[6]):4e8);
  if(!strcmp(fam,"expander")||!strcmp(fam,"prism")){ for(int v=0;v<n;v++){ sig[v]=0; tau[v]=1; } }
  else if(!strcmp(fam,"xorsat")){ xorsat_random_solution(sig); xorsat_random_solution(tau); }
  else if(planted_mode){ if(!solve_random_start(tau,budget)){ printf("unsolved n=%d\n",n); return 0; } }
  else { if(!solve_random_start(sig,budget)||!solve_random_start(tau,budget)){ printf("unsolved n=%d\n",n); return 0; } }
  if(viol(sig)||viol(tau)){ printf("endpoint not satisfying\n"); return 1; }
  printf("family=%s n=%d param=%.4f m=%d d(sig,tau)/n=%.4f\n",fam,n,par,m,dist(sig,tau)/(double)n);
  if(!strcmp(mode,"relink")){
    int ps[]={0,1,2,3,4,6,8,12,16,24,32,48,64,96,128,192,256,384,512}; int found=-1;
    for(int k=0;k<(int)(sizeof ps/sizeof ps[0]);k++){ int p=ps[k]; int md1,md2,pk1,pk2; long long h1,h2;
      int r1=relink(sig,tau,p,200LL*n,30LL*n,&md1,&h1,&pk1); int r2=r1?0:relink(tau,sig,p,200LL*n,30LL*n,&md2,&h2,&pk2);
      printf("  p=%d: %s  min_d/n fwd=%.4f%s  hops=%lld peak_seen=%d\n",p,(r1||r2)?"REACHED":"no",md1/(double)n,
        r1?"":"", h1, pk1); fflush(stdout);
      if(!r1&&!r2) printf("        rev min_d/n=%.4f hops=%lld\n",md2/(double)n,h2);
      if(r1||r2){ found=p; break; } }
    printf("RESULT family=%s n=%d param=%.3f d=%.4f Bhat=%d Bhat/n=%.5f\n",fam,n,par,dist(sig,tau)/(double)n,found,found/(double)n);
  } else if(!strcmp(mode,"spectrum")){
    tstats(sig,"sig");
    double fs[]={0.005,0.01,0.02,0.05,0.1,0.15,0.2,0.3,0.4,0.5}; int reps=argc>7?atoi(argv[7]):6; int *x=malloc(n*sizeof(int));
    for(int k=0;k<10;k++){ printf("  start_f=%.3f dists:",fs[k]);
      for(int r=0;r<reps;r++){ memcpy(x,sig,n*sizeof(int)); int nf=(int)(fs[k]*n);
        for(int t=0;t<nf;t++){ int v=rint_(n); x[v]^=1; }
        if(probsat_from(x,budget)<0){ printf(" U"); continue; } printf(" %.4f",dist(x,sig)/(double)n); }
      printf("\n"); fflush(stdout); }
  } else if(!strcmp(mode,"greedy")){
    int R=argc>7?atoi(argv[7]):20; int b0=1<<30,b1=1<<30,st;
    for(int r=0;r<R;r++){ int a=greedy(sig,tau,0,&st),b=greedy(tau,sig,0,&st),c=greedy(sig,tau,1,&st),d=greedy(tau,sig,1,&st);
      if(a>=0&&a<b0) b0=a; if(b>=0&&b<b0) b0=b; if(c>=0&&c<b1) b1=c; if(d>=0&&d<b1) b1=d; }
    printf("RESULT family=%s n=%d param=%.3f d=%.4f greedy_monotone=%d (%.5f n) greedy_detour=%d (%.5f n)\n",fam,n,par,dist(sig,tau)/(double)n,b0,b0/(double)n,b1,b1/(double)n);
  } else if(!strcmp(mode,"subform")){
    int R=argc>7?atoi(argv[7]):6; int masks[]={2,4,6,8,12,14}; const char *nm[]={"t1","t2","t1+t2","t3","t2+t3","all"};
    printf("RESULT family=%s n=%d param=%.3f d=%.4f",fam,n,par,dist(sig,tau)/(double)n);
    for(int k=0;k<6;k++){ select_sub(sig,masks[k]); int b=1<<30,st;
      for(int r=0;r<R;r++){ int a1=greedy(sig,tau,0,&st),a2=greedy(tau,sig,0,&st),a3=greedy(sig,tau,1,&st),a4=greedy(tau,sig,1,&st);
        if(a1>=0&&a1<b) b=a1; if(a2>=0&&a2<b) b=a2; if(a3>=0&&a3<b) b=a3; if(a4>=0&&a4<b) b=a4; }
      printf("  %s:m=%d,B=%d(%.5fn)",nm[k],m,b,b/(double)n); fflush(stdout); }
    printf("\n");
  } else if(!strcmp(mode,"xorbasis")){
    int mw,nb,core; int pk=xor_basis_path(sig,tau,&mw,&nb,&core);
    printf("RESULT xorbasis n=%d gamma=%.3f d=%.4f core_eqs=%d basis_used=%d max_basis_weight=%d path_peak=%d (%.5f n)\n",n,par,dist(sig,tau)/(double)n,core,nb,mw,pk,pk/(double)n);
  } else if(!strcmp(mode,"closure")){
    int R=argc>7?atoi(argv[7]):3; select_sub(sig,14); build_supports(sig);
    int masks[]={2,6,14}; const char *nm[]={"t1","t1+t2","all"};
    printf("RESULT closure family=%s n=%d param=%.3f d=%.4f",fam,n,par,dist(sig,tau)/(double)n);
    for(int k=0;k<3;k++){ select_sub(sig,masks[k]); int b=1<<30,mac=0;
      for(int r=0;r<R;r++){ int mc,p=closure_path(sig,tau,k==0?1:8,&mc); if(p>=0&&p<b){b=p;mac=mc;} }
      printf("  %s:B=%d(%.5fn,macro=%d)",nm[k],b,b/(double)n,mac); fflush(stdout); }
    printf("\n");
  } else if(!strcmp(mode,"whiten")){
    select_sub(sig,14); build_supports(sig); whitening_walk(sig,tau);
  } else if(!strcmp(mode,"fixdist")){
    long long mv=(long long)(argc>7?atof(argv[7]):2e6); printf("FP profile family=%s n=%d d(sig,tau)/n=%.4f moves=%lld:",fam,n,dist(sig,tau)/(double)n,mv);
    double ds[]={0.02,0.04,0.06,0.08,0.10,0.12,0.14,0.16,0.18,0.20,0.22,0.24,0.26,0.28,0.30};
    for(int k=0;k<15;k++){ int h=fixdist(sig,(int)(ds[k]*n),mv,24); printf(" %.2f:%d",ds[k],h); fflush(stdout); } printf("\n");
  } else if(!strcmp(mode,"faces")){
    faces_report(sig,tau);
  } else if(!strcmp(mode,"auxcore")){
    int nW,nW3,na,nU; auxcore(sig,tau,&nW,&nW3,&na,&nU);
    int d=dist(sig,tau);
    printf("RESULT auxcore n=%d d(sig,tau)=%d (%.4fn) unforced=%.4fn forced disagreements |W|=%d (%.4fn) |W3|=%d |W_aux|=%d (%.4fn, %.3f of W)\n",
      n,d,d/(double)n,nU/(double)n,nW,nW/(double)n,nW3,na,na/(double)n,nW?na/(double)nW:0);
    auxcore(tau,sig,&nW,&nW3,&na,&nU);
    printf("RESULT auxcore-reverse |W|=%d |W3|=%d |W_aux|=%d (%.4fn, %.3f of W)\n",nW,nW3,na,na/(double)n,nW?na/(double)nW:0);
  } else if(!strcmp(mode,"auxvar")){
    int nW,nW3,na,nU; auxcore(sig,tau,&nW,&nW3,&na,&nU);
    int w30,w31; int a0=auxcore_variant(sig,tau,0,&w30), a1=auxcore_variant(sig,tau,1,&w31);
    printf("RESULT n=%d d=%.4fn |W|=%d (%.4fn): WYYZ core %.3f of W (W3 %.3f of W) | support-cycle core %.3f of W | refined core %.3f of W (refined W3 %.3f of W)\n",
      n,dist(sig,tau)/(double)n,nW,nW/(double)n,na/(double)nW,nW3/(double)nW,a0/(double)nW,a1/(double)nW,w31/(double)nW);
  } else if(!strcmp(mode,"census")){
    tstats(sig,"ref"); witness_census(sig,budget,argc>7?atoi(argv[7]):4);
  } else if(!strcmp(mode,"rotate")){
    tstats(sig,"ref"); rotate_grow(sig,argc>7?atof(argv[7]):0.3,argc>8?atoi(argv[8]):n/20,argc>9?atoi(argv[9]):200000);
  } else if(!strcmp(mode,"rotwalk")){
    rotation_walk(sig,tau,argc>7?atoi(argv[7]):16);
  } else if(!strcmp(mode,"dclosure")){
    d_closure_stats(sig,tau,argc>7?atoi(argv[7]):400);
  } else if(!strcmp(mode,"anatomy")){
    tstats(sig,"sig"); init_state(sig); memcpy(nt0,nt,m*sizeof(int));
    int maxd=argc>7?atoi(argv[7]):12; int n1=0,ok=0,dep=0; int *x=malloc(n*sizeof(int)); memcpy(x,sig,n*sizeof(int)); init_state(x);
    br_tot=br_int=0; long long lens=0;
    for(int v=0;v<n;v++){ if(breakv(x,v)!=1) continue; n1++;
      int tl=2*v+(x[v]?0:1),c=-1; for(int i=occ_start[tl];i<occ_start[tl+1];i++) if(nt[occ[i]]==1){c=occ[i];break;}
      flipv(x,v); maxdep_hit=0; int r=dfs1(x,c,v,1,maxd); flipv(x,v);
      if(r){ ok++; lens+=r; } else if(maxdep_hit) dep++; }
    printf("anatomy n=%d single=%d escape_peak1=%.4f depth_capped_fail=%.4f blocked_fail=%.4f mean_len=%.3f breaks=%lld two_true_breaks=%lld frac=%.5f\n",
      n,n1,ok/(double)n1,dep/(double)n1,(n1-ok-dep)/(double)n1,ok?lens/(double)ok:0,br_tot,br_int,br_tot?br_int/(double)br_tot:0);
  }
  return 0;
}
