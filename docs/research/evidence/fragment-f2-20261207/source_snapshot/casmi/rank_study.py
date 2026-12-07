"""Shared scheduling and inner-only model choice for frozen development CV."""
import hashlib
import numpy as np


def assert_partition(training,external,inner,fresh):
    if training&external:raise ValueError('external training overlap')
    if (training|external)&fresh:raise ValueError('fresh identity exposure')
    if not inner<training:raise ValueError('inner validation must be a proper training subset')


def choose_option(options):
    if not options or not all(np.isfinite(o['mrr']) for o in options):raise ValueError('finite inner validation scores required')
    return min(options,key=lambda o:(-o['mrr'],o['penalty'] is not None,-(o['penalty'] or 0.)))


class BankView:
    def __init__(self,bank,representation,order):
        if representation not in ['raw','folded'] or order not in ['gradient','hash']:raise ValueError('unknown representation/order')
        self.base=bank;self.representation=representation;self.order=order
        self.pairs=bank.pairs;self.scale=bank.scale

    def materialize(self,x,columns):
        if self.representation=='folded':return self.base.materialize(x,columns)
        if x.shape[1]!=len(self.scale):raise ValueError('feature width mismatch')
        columns=list(columns)
        return x[:,columns].toarray()/self.scale[columns]

    def footprint(self,columns):
        return self.base.footprint(columns) if self.representation=='folded' else sorted(columns)

    def blocks(self,width=64):
        if self.order=='gradient':return self.base.blocks(width)
        if not 2<=width<=64:raise ValueError('paired block width must be 2..64')
        groups=[tuple(p['columns']) for p in self.pairs];paired={j for g in groups for j in g}
        groups += [(j,) for j in range(len(self.scale)) if j not in paired]
        groups.sort(key=lambda g:hashlib.sha256(('rank-shared-order:1:'+','.join(map(str,g))).encode()).digest())
        blocks=[];block=[]
        for group in groups:
            if len(block)+len(group)>width:blocks.append(block);block=[]
            block.extend(group)
        if block:blocks.append(block)
        return blocks
