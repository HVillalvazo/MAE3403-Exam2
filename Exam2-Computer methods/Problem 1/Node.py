# region class definitions
class Node():
    # region constructor
    def __init__(self, Name='a', Pipes=[], ExtFlow=0):
        """
        A node in a pipe network.
        :param Name:    node name (string)
        :param Pipes:   list of Pipe objects connected to this node
        :param ExtFlow: external flow into (+) or out of (-) node in cfs
        """
        # region attributes
        self.name     = Name
        self.pipes    = Pipes
        self.extFlow  = ExtFlow
        self.pressure = 0.0   # pressure at node in psi (computed after solving)
        # endregion
    # endregion

    # region methods
    def getNetFlowRate(self):
        """
        Calculate net flow into this node in cfs.
        At a balanced solution this should equal zero.
        :return: net flow (cfs)
        """
        Qtot = self.extFlow
        for p in self.pipes:
            Qtot += p.getFlowIntoNode(self.name)
        return Qtot
    # endregion
# endregion
