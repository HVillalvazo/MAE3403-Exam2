# region class definitions
class Loop():
    # region constructor
    def __init__(self, Name='A', Pipes=[]):
        """
        Defines a loop in a pipe network.
        Pipes must be listed in traversal order; traversal begins at startNode of Pipes[0].
        :param Name:  loop name (string)
        :param Pipes: list of Pipe objects making up the loop
        """
        # region attributes
        self.name  = Name
        self.pipes = Pipes
        # endregion
    # endregion

    # region methods
    def getLoopHeadLoss(self):
        """
        Net head loss (ft) traversing the loop.
        Should equal zero in a balanced network.
        :return: net head loss in ft
        """
        deltaP    = 0.0
        startNode = self.pipes[0].startNode
        for p in self.pipes:
            deltaP   += p.getFlowHeadLoss(startNode)
            startNode = p.endNode if startNode != p.endNode else p.startNode
        return deltaP
    # endregion
# endregion
