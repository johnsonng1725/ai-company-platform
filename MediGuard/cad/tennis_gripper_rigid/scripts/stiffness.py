"""Hand calculations, old compact gripper vs this one (E = 2200 MPa, solid sections, 6 N at the ball)."""
import math, numpy as np
E, F, zb = 2200., 6., 49.5
def finger(z0, zt, r, t, bar, win0, w0):
    z = np.linspace(z0, zb, 400); th = r + (t-r)*(z-z0)/(zt-z0)
    I = np.where(z < win0, 2*w0, 2*bar)*th**3/12
    m = F*(zb-z)**2/(E*I); return float(((m[1:]+m[:-1])/2*np.diff(z)).sum())
print("finger bending at the ball: old %.2f  new %.2f mm" % (finger(14.3,59.5,7,3.5,3.5,24,12), finger(14.3,59.5,7,4,4.0,20,13)))
def rack(L, h, b): return 3.6*L**3/(3*E*b*h**3/12)
print("rack pushed off the pinion: old %.2f mm (free length 24, 4.0 thick)  new: backed by the side wall to 8 mm from the pinion %.2f mm" % (rack(24.2,4.0,5.7), rack(8.2,4.0,5.7)))
print("finger tip rock from slide play 0.2 mm over 32 mm: old +-%.1f mm at the ball, new 0 (gib)" % (2*0.2/32*45.5))
print("finger bolt pull: old %.0f N on 2 plastic threads, lever 3.5 mm; new %.0f N on 2 steel nuts, lever 8.5 mm" % (F*35.2/3.5, F*48.5/8.5))
def I_web(w,t): return w*t**3/12
A1,y1,A2,y2 = 28*5,2.5,2*2.4*4,7.0; yb=(A1*y1+A2*y2)/(A1+A2)
I2=28*125/12+A1*(y1-yb)**2+2*2.4*64/12+A2*(y2-yb)**2
print("lug sideways stiffness (mid height): %.1f x" % (I2/I_web(28,5)))
