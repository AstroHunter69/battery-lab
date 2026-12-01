"""Independent linear equivalent-circuit model; SI units throughout."""
import numpy as np
import pandas as pd
from scipy.optimize import least_squares

def impedance(f, p):
    w = 2 * np.pi * np.asarray(f)
    z = p['r0'] + 1j*w*p['l']
    for b in p['branches']:
        z = z + b['r']/(1 + 1j*w*b['tau'])
    return z

def read_eis(source, negative_imag=False):
    d = pd.read_csv(source)
    required = ['frequency_hz', 'z_real_ohm', 'z_imag_ohm']
    if not set(required).issubset(d):
        raise ValueError('CSV must contain: ' + ', '.join(required))
    a = d[required].apply(pd.to_numeric, errors='raise').to_numpy(float)
    if len(a)<8 or not np.isfinite(a).all() or (a[:,0]<=0).any():
        raise ValueError('Provide at least 8 finite rows with positive frequencies.')
    a = a[np.argsort(a[:,0])]
    return a[:,0], a[:,1]+1j*a[:,2]*(-1 if negative_imag else 1)

def fit(f, z, n=2, inductance=True, weighting='relative'):
    if n not in range(5):
        raise ValueError('Choose 0–4 RC branches.')
    f, z = np.asarray(f), np.asarray(z)
    if len(f)*2 <= 1+2*n+int(inductance):
        raise ValueError('Insufficient data for this circuit.')
    scale = np.maximum(np.abs(z), max(np.max(np.abs(z))*1e-6,1e-12)) if weighting=='relative' else np.ones(len(z))
    r = max(float(np.ptp(z.real)), 1e-4)
    def unpack(x):
        v=np.exp(x)
        return {'r0':float(v[0]), 'l':float(v[-1]) if inductance else 0., 'branches':[{'r':float(v[1+2*i]),'tau':float(v[2+2*i])} for i in range(n)]}
    def residual(x):
        e=(impedance(f,unpack(x))-z)/scale
        return np.r_[e.real,e.imag]
    best=None
    rng=np.random.default_rng(17)
    for k in range(8):
        taus=np.geomspace(1/(2*np.pi*max(f)),1/(2*np.pi*min(f)),n+2)[1:-1]
        values=[max(float(min(z.real)),1e-6)]
        for tau in taus:
            values += [r/max(n,1),tau]
        if inductance: values += [max(float(z.imag[np.argmax(f)])/(2*np.pi*max(f)),1e-9)]
        x=np.log(values)+ (rng.normal(0,.9,len(values)) if k else 0)
        sol=least_squares(residual,np.clip(x,-27,18),bounds=(-28,20),max_nfev=3000)
        if best is None or sol.cost<best.cost: best=sol
    p=unpack(best.x)
    p['branches'].sort(key=lambda b:b['tau'])
    for b in p['branches']: b['c']=b['tau']/b['r']
    e=impedance(f,p)-z
    singular=np.linalg.svd(best.jac,compute_uv=False)
    return p, {'rmse_ohm':float(np.sqrt(np.mean(np.abs(e)**2))), 'relative_rmse_percent':float(100*np.sqrt(np.mean(np.abs(e/np.maximum(abs(z),1e-12))**2))), 'max_error_ohm':float(max(abs(e))), 'success':bool(best.success), 'jacobian_condition':float(singular[0]/max(singular[-1],1e-30)), 'evaluations':int(best.nfev), 'message':best.message}

def simulate(t, current, p, ocv=3.7, initial=None):
    """Positive discharge; zero-order-hold current on [t[k],t[k+1])."""
    t=np.asarray(t,float); current=np.asarray(current,float)
    if len(t)<2 or t.shape!=current.shape or not np.isfinite(t).all() or not np.isfinite(current).all() or (np.diff(t)<=0).any():
        raise ValueError('Time and current must be finite, equally sized, with strictly increasing time.')
    state=np.zeros(len(p['branches'])) if initial is None else np.array(initial,float)
    v=np.empty(len(t))
    # L dI/dt uses backward finite differences; finite-rise sampled approximation.
    di=np.r_[0,np.diff(current)/np.diff(t)]
    for k in range(len(t)):
        if k:
            for j,b in enumerate(p['branches']):
                a=np.exp(-(t[k]-t[k-1])/b['tau'])
                state[j]=a*state[j]+b['r']*(1-a)*current[k-1]
        v[k]=ocv-p['r0']*current[k]-sum(state)-p['l']*di[k]
    return v

def metrics(actual,pred):
    actual=np.asarray(actual); e=np.asarray(pred)-actual
    ss=float(np.sum((actual-np.mean(actual))**2))
    return {'rmse_mv':float(1000*np.sqrt(np.mean(e**2))), 'mae_mv':float(1000*np.mean(abs(e))), 'max_error_mv':float(1000*max(abs(e))), 'bias_mv':float(1000*np.mean(e)), 'r_squared':float(1-np.sum(e**2)/ss) if ss>0 else None}

TRUTH={'r0':.015,'l':2e-6,'branches':[{'r':.012,'tau':.025},{'r':.025,'tau':2.5}]}
def synthetic(seed=7,noise=.003):
    rng=np.random.default_rng(seed); f=np.geomspace(.01,10000,100); z=impedance(f,TRUTH)
    z=z+noise*abs(z)*(rng.normal(size=len(f))+1j*rng.normal(size=len(f)))/np.sqrt(2)
    return f,z
