from pathlib import Path
import pandas as pd
import numpy as np
from model import *
p=Path(__file__).parent/'examples';p.mkdir(exist_ok=True)
f,z=synthetic();pd.DataFrame({'frequency_hz':f,'z_real_ohm':z.real,'z_imag_ohm':z.imag}).to_csv(p/'eis_2rc.csv',index=False)
t=np.linspace(0,120,1201);i=np.where(((t>=10)&(t<40))|((t>=60)&(t<90)),2.,0.)
v=simulate(t,i,TRUTH)+np.random.default_rng(9).normal(0,.001,len(t))
pd.DataFrame({'time_s':t,'current_a':i,'voltage_v':v}).to_csv(p/'pulse_validation.csv',index=False)
