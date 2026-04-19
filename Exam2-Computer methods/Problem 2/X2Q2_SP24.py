# region imports
from math import sin
import math
import numpy as np
from scipy.integrate import solve_ivp
from matplotlib import pyplot as plt
# endregion

# region function definitions
def odeSystem(t, X, *args):
    """
    ODE system for the RLC circuit with v(t) = A*sin(w*t+phi) driving voltage.
    Circuit topology (from diagram):
      - v(t) source in series with inductor L on the left loop
      - i1 flows through the inductor (left branch)
      - i2 flows through resistor R (right branch, parallel with capacitor C)
      - KVL left loop:   v(t) - L*di1/dt - R*(i1 - i2) = 0
      - KVL right loop:  R*(i1 - i2) - Vc = 0,  and  i2 = C * dVc/dt

    State variables:  X[0] = i1,  X[1] = i2
    Voltage across capacitor: Vc = R*(i1 - i2)  (derived from KVL)
    Capacitor current:  i2 = C * dVc/dt  =>  di2/dt = (1/C) * d(R*(i1-i2))/dt
                                              di2/dt = (R/C)*(di1/dt - di2/dt)

    Solving simultaneously:
      From left-loop KVL:
        L*di1/dt = v(t) - R*(i1 - i2)
        di1/dt   = [v(t) - R*(i1 - i2)] / L

      From capacitor branch:
        di2/dt = (R/C)*(di1/dt - di2/dt)
        di2/dt * (1 + R/C) = (R/C)*di1/dt
        Wait — more carefully:
          Vc = R*(i1-i2)  and  i2 = C*dVc/dt
          dVc/dt = R*(di1/dt - di2/dt)
          i2/C   = R*(di1/dt - di2/dt)
          i2/(R*C) = di1/dt - di2/dt
          di2/dt   = di1/dt - i2/(R*C)

    :param t:    current time
    :param X:    [i1, i2]
    :param args: (fn, L, R, C)  where fn(t) returns driving voltage
    :return:     [di1/dt, di2/dt]
    """
    fn, L, R, C = args
    i1 = X[0]
    i2 = X[1]
    vt = fn(t)

    # di1/dt from KVL around outer left loop: v(t) = L*di1/dt + R*(i1-i2)
    i1dot = (vt - R * (i1 - i2)) / L

    # di2/dt from capacitor branch: i2 = C*dVc/dt, Vc = R*(i1-i2)
    # => dVc/dt = R*(i1dot - i2dot)  and  i2/C = dVc/dt
    # => i2dot = i1dot - i2/(R*C)
    i2dot = i1dot - i2 / (R * C)

    return [i1dot, i2dot]


def simulate(L=20, R=10, C=0.05, A=20, f=20, p=0, t=10, pts=500):
    """
    Simulate transient behavior of the RLC circuit using solve_ivp.
    :param L:   Inductance (H)
    :param R:   Resistance (ohm)
    :param C:   Capacitance (F)
    :param A:   Amplitude of driving voltage (V)
    :param f:   frequency in rad/s  (omega, not Hz)
    :param p:   phase in degrees
    :param t:   simulation end time (s)
    :param pts: number of time points
    :return:    solve_ivp result object  (I.t = time array, I.y[0]=i1, I.y[1]=i2)
    """
    phi = p * math.pi / 180.0          # phase in radians
    vin = lambda t: A * sin(f * t + phi)  # driving voltage callback (f is already in rad/s)
    myargs = (vin, L, R, C)
    x0 = [0, 0]                        # initial conditions: i1(0)=0, i2(0)=0
    tList = np.linspace(0, t, int(pts))
    I = solve_ivp(odeSystem, t_span=[0, t], y0=x0, t_eval=tList, args=myargs, max_step=t/pts)
    return I


def doPlot(*args, ax=None):
    """
    Plot i1(t), i2(t) on primary axis and Vc(t) on secondary axis.
    Works both standalone (CLI) and embedded in a Qt GUI when ax is provided.
    :param args: tuple containing (R, tList, solve_ivp result)
    :param ax:   matplotlib axes object (None = create new figure)
    """
    if ax is None:
        ax = plt.subplot()
        QTPlotting = False
    else:
        QTPlotting = True

    R, tList, I = args[0]
    ax.clear()

    # Plot i1 and i2 on left axis
    ax.plot(tList, I.y[0], linestyle='solid',  color='k', label=r'$i_1(t)$')
    ax.plot(tList, I.y[1], linestyle='dashed',  color='k', label=r'$i_2(t)$')
    ax.set_xlim(0, max(tList))
    minI   = min(min(I.y[0]), min(I.y[1]))
    maxI   = max(max(I.y[0]), max(I.y[1]))
    rangeI = abs(maxI - minI)
    ax.set_ylim(minI - 0.01 * rangeI, maxI + 0.01 * rangeI)
    ax.tick_params(axis='both', which='both', direction='in', top=True, labelsize=12)
    ax.tick_params(axis='both', grid_linewidth=1, grid_linestyle='solid', grid_alpha=0.5)
    ax.grid(True)
    ax.set_xlabel('t (s)', fontsize=12)
    ax.set_ylabel(r'$i_1,\ i_2\ (A)$', fontsize=12)

    # Plot Vc on right axis (twin)
    ax1    = ax.twinx()
    yvals  = R * (I.y[1] - I.y[0])       # Vc = R*(i2 - i1)  — voltage across capacitor
    yrange = abs(max(yvals) - min(yvals))
    ax1.plot(tList, yvals, linestyle='dotted', color='k', label=r'$V_c(t)$')
    ax1.set_ylim(min(yvals) - yrange * 0.01, max(yvals) + yrange * 0.01)
    ax1.tick_params(axis='y', which='both', direction='in', right=True, labelsize=12)
    ax.legend(fontsize=12)
    ax1.legend(loc='lower right', fontsize=12)
    ax1.set_ylabel(r'$V_c(t)\ (V)$', fontsize=12)

    if not QTPlotting:
        plt.show()


def main():
    """
    Standalone test: simulate and plot default circuit.
    R=10Ω, L=20H, C=0.05F, v(t)=20*sin(20*t+0)
    """
    L, R, C = 20, 10, 0.05
    I = simulate(L=L, R=R, C=C, A=20, f=20, p=0, t=10, pts=500)
    doPlot((R, I.t, I))
# endregion

# region function calls
if __name__ == "__main__":
    main()
# endregion
