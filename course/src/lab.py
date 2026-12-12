"""Reproduce the 6T experiment in chapter 11. Needs the pinned OpenRAM checkout and ngspice."""
from pathlib import Path
import os, json, subprocess, numpy as np
base=Path(__file__).resolve().parents[1]
out=base/'lab'
out.mkdir(exist_ok=True)
sp=os.getenv('NGSPICE','ngspice')
for cap in (25,50,100):
    name=f'cell_{cap}f'
    deck=f"""FreePDK45 single cell. Read Q=0, write Q=1, read back. Ideal switches.
.include ../../OpenRAM/technology/freepdk45/models/tran_models/models_nom/NMOS_VTG.inc
.include ../../OpenRAM/technology/freepdk45/models/tran_models/models_nom/PMOS_VTG.inc
.include ../../OpenRAM/technology/freepdk45/sp_lib/cell_1rw.sp
.options num_threads=1 method=gear maxord=2 reltol=0.001 trtol=7
.temp 27
Vdd vdd 0 1
Xmem bl br wl vdd 0 cell_1rw
Cbl bl 0 {cap}f
Cbr br 0 {cap}f
.model driver sw(ron=80 roff=1e12 vt=0.5 vh=0.01)
SpL bl vdd pre 0 driver
SpR br vdd pre 0 driver
SwL bl vdd wr 0 driver
SwR br 0 wr 0 driver
Vpre pre 0 PWL(0 1 .65n 1 .68n 0 1.5n 0 1.53n 1 2.1n 1 2.13n 0 3.2n 0 3.23n 1 3.95n 1 3.98n 0)
Vwr wr 0 PWL(0 0 2.25n 0 2.28n 1 2.82n 1 2.85n 0)
Vwl wl 0 PWL(0 0 .8n 0 .84n 1 1.34n 1 1.38n 0 2.4n 0 2.44n 1 3n 1 3.04n 0 4.1n 0 4.14n 1 4.64n 1 4.68n 0)
.ic v(xmem.q)=0 v(xmem.q_bar)=1
.tran 1p 5n 0 1p
.control
set num_threads=1
run
set wr_singlescale
set wr_vecnames
wrdata {name}.txt v(wl) v(bl) v(br) v(xmem.q) v(xmem.q_bar) v(pre) v(wr)
quit
.endc
.end
"""
    (out/f'{name}.sp').write_text(deck,encoding='ascii')
    r=subprocess.run([sp,'-n','-b','-o',name+'.log',name+'.sp'],cwd=out,capture_output=True,timeout=180,env=dict(os.environ,OMP_NUM_THREADS='1'))
    log=(out/f'{name}.log').read_text(errors='replace')
    if r.returncode or 'Error' in log or 'aborted' in log:raise RuntimeError(log[:2000])
    data=np.loadtxt(out/f'{name}.txt',skiprows=1)
    t=np.arange(0,5001)*1e-12
    wl,bl,br,q,qb,pre,wr=[np.interp(t,data[:,0],v) for v in data[:,1:].T]
    assert t[-1]<=data[-1,0]+1e-15 and q[2000]<.1 and q[3600]>.9 and q[5000]>.9 and qb[5000]<.1
    t100=np.where((br-bl>.1)&(t>=.8e-9))[0][0]-820
    m=dict(load_fF=cap,read_peak_Q_mV=round(max(q[800:1381])*1000,2),t_to_100mV_ps=int(t100),
           diff_at_920ps_mV=round((br[920]-bl[920])*1000,2),Q_at_3p6ns_V=round(q[3600],4),
           BL_minus_BR_at_4p22ns_mV=round((bl[4220]-br[4220])*1000,2),Q_at_5ns_V=round(q[-1],4))
    print(m,flush=True)
    np.savetxt(out/f'{name}.csv',np.array([t*1e12,wl,bl,br,q,qb,pre,wr]).T,delimiter=',',header='ps,WL,BL,BR,Q,Qb,PRE,WR',comments='',fmt=['%.0f']+['%.6f']*7)
    (out/f'{name}.json').write_text(json.dumps(m,indent=2),encoding='utf8')
    (out/f'{name}.txt').unlink()
