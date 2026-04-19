# region imports
from scipy.optimize import fsolve
import numpy as np
from Fluid import Fluid
from Node import Node
# endregion

# region class definitions
class PipeNetwork():
    # region constructor
    def __init__(self, Pipes=[], Loops=[], Nodes=[], fluid=Fluid()):
        """
        A pipe network built from Pipe, Node, Loop, and Fluid objects.
        All units are imperial: lengths in ft, diameters in inches, flow in cfs, pressure in psi.
        :param Pipes:  list of Pipe objects
        :param Loops:  list of Loop objects
        :param Nodes:  list of Node objects
        :param fluid:  Fluid object
        """
        # region attributes
        self.loops = Loops
        self.nodes = Nodes
        self.fluid = fluid
        self.pipes = Pipes
        # endregion
    # endregion

    # region methods
    def findFlowRates(self):
        """
        Solve for flow rates in all pipes using fsolve.
        Equations: one node mass-balance per node + one head-loss per loop.
        :return: array of solved flow rates (cfs)
        """
        # (nodes-1) + loops = pipes equations (one node eq is redundant)
        Q0 = np.full(len(self.pipes), 1.0)  # initial guess: 1 cfs per pipe

        def fn(q):
            """
            Residual function for fsolve.
            :param q: flow rate guess array (one entry per pipe)
            :return: list of residuals (node + loop equations)
            """
            for i, p in enumerate(self.pipes):
                p.Q = q[i]
            L  = self.getNodeFlowRates()[:-1]   # drop last redundant node eq
            L += self.getLoopHeadLosses()
            return L

        fsolve(fn, Q0)

    def getNodeFlowRates(self):
        """Net flow balance residual for every node (cfs)."""
        return [n.getNetFlowRate() for n in self.nodes]

    def getLoopHeadLosses(self):
        """Head loss residual for every loop (ft)."""
        return [l.getLoopHeadLoss() for l in self.loops]

    def getPipe(self, name):
        """
        Retrieve a Pipe object by name (e.g. 'a-b').
        :param name: pipe name string
        :return: Pipe object or None
        """
        for p in self.pipes:
            if name == p.Name():
                return p

    def getNodePipes(self, node):
        """Return list of pipes connected to a given node name."""
        return [p for p in self.pipes if p.oContainsNode(node)]

    def nodeBuilt(self, node):
        """Check whether a Node object already exists for a given node name."""
        return any(n.name == node for n in self.nodes)

    def getNode(self, name):
        """
        Retrieve a Node object by name.
        :param name: node name string
        :return: Node object or None
        """
        for n in self.nodes:
            if n.name == name:
                return n

    def buildNodes(self):
        """
        Automatically create Node objects from the endpoints of all Pipe objects.
        Call this after all pipes have been added.
        """
        for p in self.pipes:
            if not self.nodeBuilt(p.startNode):
                self.nodes.append(Node(p.startNode, self.getNodePipes(p.startNode)))
            if not self.nodeBuilt(p.endNode):
                self.nodes.append(Node(p.endNode,   self.getNodePipes(p.endNode)))

    def computePressures(self, refNode, refPressure_psi):
        """
        Compute pressure at every node (psi) by walking the network from a reference node.
        Pressure drops in the direction of flow:
            P_downstream = P_upstream - gamma * h_f   (converted to psi)
        gamma in lb/ft^3, h_f in ft  =>  pressure change in lb/ft^2, divide by 144 to get psi.
        :param refNode:        name of the node whose pressure is known
        :param refPressure_psi: known pressure at refNode in psi
        """
        gamma = self.fluid.gamma  # lb/ft^3

        # Initialize all nodes
        for n in self.nodes:
            n.pressure = None
        self.getNode(refNode).pressure = refPressure_psi

        # BFS/iterative walk until all nodes assigned
        assigned = True
        while assigned:
            assigned = False
            for p in self.pipes:
                sn = self.getNode(p.startNode)
                en = self.getNode(p.endNode)
                h_f_psi = gamma * p.frictionHeadLoss() / 144.0  # psi

                # Positive Q: flow goes startNode -> endNode
                if p.Q >= 0:
                    if sn.pressure is not None and en.pressure is None:
                        en.pressure = sn.pressure - h_f_psi
                        assigned = True
                    elif en.pressure is not None and sn.pressure is None:
                        sn.pressure = en.pressure + h_f_psi
                        assigned = True
                else:
                    # Negative Q: flow goes endNode -> startNode
                    if en.pressure is not None and sn.pressure is None:
                        sn.pressure = en.pressure - h_f_psi
                        assigned = True
                    elif sn.pressure is not None and en.pressure is None:
                        en.pressure = sn.pressure + h_f_psi
                        assigned = True

    # region print methods
    def printPipeFlowRates(self):
        """Print flow rate (cfs) and Reynolds number for each pipe."""
        for p in self.pipes:
            print('The flow in segment {} is {:0.2f} (cfs) and Re={:0.1f}'.format(
                p.Name(), p.Q, p.Re()))

    def printNetNodeFlows(self):
        """Print net flow balance at each node (should be ~0)."""
        for n in self.nodes:
            print('net flow into node {} is {:0.2f} (cfs)'.format(
                n.name, n.getNetFlowRate()))

    def printLoopHeadLoss(self):
        """Print net head loss around each loop in psi (should be ~0)."""
        gamma = self.fluid.gamma
        for l in self.loops:
            hl_psi = gamma * l.getLoopHeadLoss() / 144.0
            print('head loss for loop {} is {:0.2f} (psi)'.format(l.name, hl_psi))

    def printPipeHeadLosses(self):
        """Print head loss for each pipe in inches of water."""
        for p in self.pipes:
            print('head loss in pipe {} (L={:.2f} in, d={:.2f} in) is {:0.2f} in of water'.format(
                p.Name(), p.length, p.d_in, p.headLossInches()))

    def printNodePressures(self):
        """Print pressure at each node in psi."""
        for n in self.nodes:
            print('Pressure at node {} = {:.2f} psi'.format(n.name, n.pressure))
    # endregion
    # endregion
# endregion
