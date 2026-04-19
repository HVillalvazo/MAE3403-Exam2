# region imports
import math
import numpy as np
from scipy.optimize import fsolve
from Fluid import Fluid
# endregion

# region class definitions
class Pipe():
    # region constructor
    def __init__(self, Start='a', End='b', L=100, D=12, r=0.00085, fluid=Fluid()):
        """
        Defines a pipe in imperial units.
        Flow is defined as positive from startNode (alphabetically lower) to endNode (higher).
        :param Start: start node name (string)
        :param End:   end node name (string)
        :param L:     pipe length in feet (float)
        :param D:     pipe diameter in inches (float)
        :param r:     pipe roughness in feet (float)
        :param fluid: a Fluid object
        """
        # region attributes
        self.startNode = min(Start, End)
        self.endNode   = max(Start, End)
        self.length    = L             # ft
        self.r         = r             # ft
        self.fluid     = fluid

        self.d         = D / 12.0                        # diameter in ft
        self.d_in      = D                               # diameter in inches (for reporting)
        self.relrough  = self.r / self.d                 # relative roughness (dimensionless)
        self.A         = math.pi / 4.0 * self.d ** 2    # cross-sectional area in ft^2
        self.Q         = 1.0                             # initial flow guess in cfs
        # endregion
    # endregion

    # region methods
    def V(self):
        """
        Calculate average flow velocity in ft/s from self.Q (cfs).
        :return: velocity in ft/s
        """
        return self.Q / self.A  # Q in cfs, A in ft^2

    def Re(self):
        """
        Calculate the Reynolds number.
        Re = rho * V * D / mu  (all imperial units)
        :return: Reynolds number (dimensionless)
        """
        return self.fluid.rho * abs(self.V()) * self.d / self.fluid.mu

    def FrictionFactor(self):
        """
        Calculate the Darcy-Weisbach friction factor.
        Uses Colebrook-White for turbulent (Re >= 4000),
        f = 64/Re for laminar (Re <= 2000),
        and a blended value for transitional flow.
        :return: Darcy friction factor (dimensionless)
        """
        Re = self.Re()
        rr = self.relrough

        def colebrook(f_guess):
            """Colebrook-White implicit equation residual."""
            cb = lambda f: 1.0 / np.sqrt(f) + 2.0 * np.log10(rr / 3.7 + 2.51 / (Re * np.sqrt(f)))
            result = fsolve(cb, [0.02], full_output=False)
            return float(result[0])

        def laminar():
            return 64.0 / Re

        if Re < 1e-6:
            return 0.02   # essentially no flow — return a default
        if Re >= 4000:
            return colebrook(0.02)
        if Re <= 2000:
            return laminar()
        # Transitional: linear interpolation between laminar and turbulent
        f_lam = laminar()
        f_cb  = colebrook(0.02)
        return f_lam + (Re - 2000.0) / (4000.0 - 2000.0) * (f_cb - f_lam)

    def frictionHeadLoss(self):
        """
        Darcy-Weisbach head loss in feet of fluid.
        h_f = f * (L/D) * V^2 / (2*g)
        :return: head loss magnitude in feet of water (always positive)
        """
        g  = 32.174  # ft/s^2
        ff = self.FrictionFactor()
        V  = abs(self.V())
        return ff * (self.length / self.d) * V ** 2 / (2.0 * g)

    def headLossInches(self):
        """
        Head loss converted to inches of water.
        :return: head loss in inches of water (always positive)
        """
        return self.frictionHeadLoss() * 12.0  # ft -> inches

    def getFlowHeadLoss(self, s):
        """
        Returns the signed head loss in ft when traversing the loop starting from node s.
        Sign accounts for both traversal direction and flow direction.
        :param s: the node we are traversing FROM
        :return: signed head loss in ft
        """
        nTraverse = 1 if s == self.startNode else -1
        nFlow     = 1 if self.Q >= 0 else -1
        return nTraverse * nFlow * self.frictionHeadLoss()

    def getFlowIntoNode(self, n):
        """
        Returns flow rate (cfs) INTO node n from this pipe.
        Positive Q flows from startNode -> endNode.
        :param n: node name
        :return: flow into node n in cfs
        """
        if n == self.startNode:
            return -self.Q   # flow leaves startNode
        return self.Q        # flow enters endNode

    def Name(self):
        """Return pipe name as 'start-end'."""
        return self.startNode + '-' + self.endNode

    def oContainsNode(self, node):
        """Check whether this pipe connects to node."""
        return self.startNode == node or self.endNode == node
    # endregion
# endregion
