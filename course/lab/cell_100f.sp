FreePDK45 single cell. Read Q=0, write Q=1, read back. Ideal switches.
.include ../../OpenRAM/technology/freepdk45/models/tran_models/models_nom/NMOS_VTG.inc
.include ../../OpenRAM/technology/freepdk45/models/tran_models/models_nom/PMOS_VTG.inc
.include ../../OpenRAM/technology/freepdk45/sp_lib/cell_1rw.sp
.options num_threads=1 method=gear maxord=2 reltol=0.001 trtol=7
.temp 27
Vdd vdd 0 1
Xmem bl br wl vdd 0 cell_1rw
Cbl bl 0 100f
Cbr br 0 100f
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
wrdata cell_100f.txt v(wl) v(bl) v(br) v(xmem.q) v(xmem.q_bar) v(pre) v(wr)
quit
.endc
.end
