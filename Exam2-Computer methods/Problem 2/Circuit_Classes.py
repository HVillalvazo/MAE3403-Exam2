# region imports
from X2Q2_SP24 import doPlot, simulate
from PyQt5 import QtWidgets as qtw
from PyQt5 import QtGui as qtg
from PyQt5 import QtCore as qtc
from abc import ABC, abstractmethod
# these imports are necessary for drawing a matplotlib graph on the GUI
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT
from matplotlib.figure import Figure
# endregion

# region RLC circuit classes (MVC)
class circuitModel():
    def __init__(self):
        """
        Stores the circuit component lists. Not deeply used in this implementation
        since the simulation is handled by X2Q2_SP24, but included for MVC completeness.
        """
        self.nodes         = []
        self.resistors     = []
        self.capacitors    = []
        self.inductors     = []
        self.voltageSources = []
        self.wires         = []


class circuitView():
    def __init__(self, dw=None):
        """
        Constructs the view: sets up the circuit image label and the matplotlib plot.
        :param dw: tuple of display widget containers passed from the controller
        """
        if dw is not None:
            self.setDisplayWidgets(dw)
            self.setupImageLabel()
            self.setupPlot()

    def setDisplayWidgets(self, dw=None):
        """
        Unpacks the display widget containers tuple into named attributes.
        :param dw: (layout_VertMain, layout_VertInput, form_widget)
        """
        if dw is not None:
            self.layout_VertMain  = dw[0]   # main vertical layout (holds toolbar + canvas)
            self.layout_VertInput = dw[1]   # input group box layout (holds image label)
            self.form             = dw[2]   # top-level QWidget (needed for toolbar parent)

    def setupImageLabel(self):
        """
        Loads Circuit1.png into a QLabel and inserts it into the input group box layout.
        """
        self.pixMap = qtg.QPixmap()          # instantiate a QPixmap object
        self.pixMap.load("Circuit1.png")     # load the circuit image
        self.image_label = qtw.QLabel()      # instantiate a QLabel to display the image
        self.image_label.setPixmap(self.pixMap)
        self.image_label.setAlignment(qtc.Qt.AlignCenter)
        self.layout_VertInput.addWidget(self.image_label)

    def setupPlot(self):
        """
        Creates the matplotlib figure, canvas, axes, and navigation toolbar,
        then embeds them into the main vertical layout of the GUI.
        """
        self.figure  = Figure(figsize=(8, 8), tight_layout=True, frameon=True, facecolor='none')
        self.canvas  = FigureCanvasQTAgg(self.figure)
        self.ax      = self.figure.add_subplot()
        self.toolbar = NavigationToolbar2QT(self.canvas, self.form)
        self.layout_VertMain.addWidget(self.toolbar)
        self.layout_VertMain.addWidget(self.canvas)

    def doPlot(self, args):
        """
        Clears the current figure, re-creates the axes, and calls doPlot from X2Q2_SP24.
        :param args: (R, tList, solve_ivp result)
        """
        self.canvas.figure.clear()
        self.ax = self.figure.add_subplot()
        doPlot(args, ax=self.ax)
        self.canvas.draw()


class circuitController():
    def __init__(self, args):
        """
        Constructor for the circuit controller.
        Unpacks input and display widget tuples, instantiates the Model and View.
        :param args: ( (inputWidgets tuple), (displayWidgets tuple) )
                     inputWidgets  = (le_Inductance, le_Resistance, le_Capacitence,
                                      le_Amplitude, le_Freq, le_Phase,
                                      le_simTime, le_simPts)
                     displayWidgets = (layout_VertMain, layout_VertInput, form_widget)
        """
        self.inputWidgets, self.displayWidgets = args

        # unpack the eight input line-edit widgets
        (self.le_Inductance,
         self.le_Resistance,
         self.le_Capacitence,
         self.le_Amplitude,
         self.le_Freq,
         self.le_Phase,
         self.le_simTime,
         self.le_simPts) = self.inputWidgets

        self.Model = circuitModel()
        self.View  = circuitView(dw=self.displayWidgets)

    def calculate(self):
        """
        Reads values from the GUI line edits, runs the ODE simulation,
        and updates the plot.
        Step 1: read inputs and convert to float.
        Step 2: call simulate() from X2Q2_SP24.
        Step 3: pass results to the view for plotting.
        """
        # Step 1 — read and convert all inputs
        L   = float(self.le_Inductance.text())    # Inductance in H
        R   = float(self.le_Resistance.text())    # Resistance in ohm
        C   = float(self.le_Capacitence.text())   # Capacitance in F
        A   = float(self.le_Amplitude.text())     # Voltage amplitude in V
        f   = float(self.le_Freq.text())          # Angular frequency in rad/s
        p   = float(self.le_Phase.text())         # Phase in degrees
        t   = float(self.le_simTime.text())       # Simulation end time in s
        pts = int(float(self.le_simPts.text()))   # Number of simulation points

        # Step 2 — simulate
        I = simulate(L=L, R=R, C=C, A=A, f=f, p=p, t=t, pts=pts)

        # Step 3 — update the plot
        self.View.doPlot((R, I.t, I))
# endregion
