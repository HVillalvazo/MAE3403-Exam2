# region class definitions
class Fluid():
    # region constructor
    def __init__(self, mu=20.50e-6, gamma=62.3):
        """
        Defines fluid properties in imperial (English) units.
        Default properties are for room-temperature water.
        :param mu: dynamic viscosity in lb*s/ft^2
        :param gamma: specific weight in lb/ft^3
        """
        # region attributes
        self.mu = mu          # dynamic viscosity in lb*s/ft^2
        self.gamma = gamma    # specific weight in lb/ft^3
        self.rho = gamma / 32.174  # density in slugs/ft^3  (rho = gamma/g)
        # endregion
    # endregion
# endregion
