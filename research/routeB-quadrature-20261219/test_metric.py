import unittest
from metric_probe import *
class MetricTests(unittest.TestCase):
    def test_independent_metric_at_rational_point(self):
        h2,q,P1,P2,PI,X=geom(F(1,4));lam=[F(1,10),F(2,10),F(3,10),F(4,10)]
        ll=dict(zip(L,map(sp.Rational,lam)));E=sp.Matrix.hstack(*[(X.row(i)-X.row(0)).T for i in (1,2,3)])
        x=X.T*sp.Matrix(list(map(sp.Rational,lam)));r2=x.dot(x);z=E.T*x
        G=(E.T*E)/r2-z*z.T/r2**2;sd=sp.sqrt(G.det());p=WP[0].subs(ll);p1=WP[1].subs(ll);f=WF[0].subs(ll)
        self.assertEqual(F(sd*p.dot(G.inv()*p)),evaluate(P1,lam)/(1-evaluate(q,lam)))
        self.assertEqual(F(f.dot(G*f)/sd),evaluate(P2,lam))
        self.assertEqual(F(f.dot(G*p.cross(p1))/sd),evaluate(PI,lam))
    def test_energy_polynomial_degrees_and_exact_reference(self):
        _,_,_,P2,PI,_=geom(F(1,8));r=certified_rule(96)
        self.assertLessEqual(max(map(sum,P2)),4);self.assertLessEqual(max(map(sum,PI)),5)
        for P in (P2,PI):self.assertTrue(certified_eval(P,None,r,96).contains(integ(P)))
    def test_mass_reference_tail(self):
        h2,q,P,_,_,_=geom(F(1,8));a,e=analytic_mass(P,q,h2,5);b,f=analytic_mass(P,q,h2,7)
        self.assertLess(f,e);self.assertLessEqual(abs(a-b),e+f)
if __name__=='__main__':unittest.main()
