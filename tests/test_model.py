import unittest,io
import numpy as np
from model import *
class ModelTests(unittest.TestCase):
    def test_recovery(self):
        f,z=synthetic(noise=0); p,m=fit(f,z)
        self.assertLess(m['rmse_ohm'],1e-8)
        self.assertAlmostEqual(p['r0'],TRUTH['r0'],places=6)
        for a,b in zip(p['branches'],TRUTH['branches']):
            self.assertAlmostEqual(a['tau'],b['tau'],places=5)
    def test_rc_step(self):
        p={'r0':.1,'l':0,'branches':[{'r':.2,'tau':2}]}
        t=np.array([0,1,2,4.]);v=simulate(t,np.ones(4),p)
        np.testing.assert_allclose(v,3.7-.1-.2*(1-np.exp(-t/2)))
    def test_import(self):
        f,z=synthetic();s=pd.DataFrame({'frequency_hz':f,'z_real_ohm':z.real,'z_imag_ohm':-z.imag}).to_csv(index=False)
        a,b=read_eis(io.StringIO(s),True);np.testing.assert_allclose(b,z)
        with self.assertRaises(ValueError):read_eis(io.StringIO('frequency_hz,z_real_ohm,z_imag_ohm\n0,1,2'))
    def test_no_rc_no_l(self):
        f=np.geomspace(.1,100,20);p,m=fit(f,np.full(20,.02+0j),0,False)
        self.assertAlmostEqual(p['r0'],.02,places=8)
    def test_metrics_and_invalid_time(self):
        self.assertEqual(metrics([1,2],[1,2])['rmse_mv'],0)
        with self.assertRaises(ValueError):simulate([0,0],[1,1],TRUTH)
if __name__=='__main__': unittest.main()
