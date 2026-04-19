# region imports
from Fluid import Fluid
from Pipe import Pipe
from Loop import Loop
from PipeNetwork import PipeNetwork
# endregion

# region function definitions
def main():
    """
    SP 2026 Exam 2 – Problem 1
    Analyzes the pipe network (nodes a–j) and outputs:
      i)   flow rate and direction in each pipe (cfs)
      ii)  head loss in each pipe (inches of water)
      iii) pressure at each node (psi), given P_h = 80 psi

    Pipe materials / roughness:
      - 12" and 16" pipes: cast iron, r = 0.00085 ft
      - 18" and 24" pipes: concrete,  r = 0.003   ft

    Fluid: room-temperature water, mu = 20.50e-6 lb*s/ft^2, gamma = 62.3 lb/ft^3
    All pipe lengths in feet, diameters in inches.
    """

    # region fluid
    water = Fluid(mu=20.50e-6, gamma=62.3)
    # endregion

    # region roughness values (ft)
    r_cast_iron = 0.00085   # 12" and 16" pipes
    r_concrete  = 0.003     # 18" and 24" pipes
    # endregion

    # region pipe network setup
    PN = PipeNetwork(fluid=water)

    # --- Pipes: Pipe(Start, End, Length[ft], Diameter[in], roughness[ft], fluid) ---
    # Top row (18" concrete): a-b, b-c, c-d
    PN.pipes.append(Pipe('a', 'b', 1000, 18, r_concrete,  water))
    PN.pipes.append(Pipe('b', 'c',  500, 18, r_concrete,  water))
    PN.pipes.append(Pipe('c', 'd',  500, 18, r_concrete,  water))

    # Vertical pipes (16" cast iron): b-e, c-f, d-g
    PN.pipes.append(Pipe('b', 'e',  800, 16, r_cast_iron, water))
    PN.pipes.append(Pipe('c', 'f',  800, 16, r_cast_iron, water))
    PN.pipes.append(Pipe('d', 'g',  800, 16, r_cast_iron, water))

    # Middle row (12" cast iron): e-f, f-g
    PN.pipes.append(Pipe('e', 'f',  500, 12, r_cast_iron, water))
    PN.pipes.append(Pipe('f', 'g',  500, 12, r_cast_iron, water))

    # Left vertical (24" concrete): a-h
    PN.pipes.append(Pipe('a', 'h', 1600, 24, r_concrete,  water))

    # Vertical pipes (18" concrete): e-i, g-j
    PN.pipes.append(Pipe('e', 'i',  800, 18, r_concrete,  water))
    PN.pipes.append(Pipe('g', 'j',  800, 18, r_concrete,  water))

    # Bottom row (24" concrete): h-i, i-j
    PN.pipes.append(Pipe('h', 'i', 1000, 24, r_concrete,  water))
    PN.pipes.append(Pipe('i', 'j', 1000, 24, r_concrete,  water))
    # endregion

    # region build nodes
    PN.buildNodes()
    # endregion

    # region external flows (cfs)
    # Supply at h: +10 cfs in; supply at d: +2 cfs in
    # Demand at e (A label): -3 cfs out; demand at f (5 cfs label): -5 cfs out
    PN.getNode('h').extFlow =  10.0   # 10 cfs enters at h (supply)
    PN.getNode('d').extFlow =  -2.0   # 2 cfs leaves at d (demand, arrow exits top-right)
    PN.getNode('e').extFlow =  -3.0   # 3 cfs leaves at e (demand, label A)
    PN.getNode('f').extFlow =  -5.0   # 5 cfs leaves at f (demand)
    # 10 - 2 - 3 - 5 = 0  => network is balanced, no demand at j
    # endregion

    # region loops (pipes listed in traversal order, CCW starting from top-left)
    # Loop A: top-left rectangle  a->b->e->i->h->a
    PN.loops.append(Loop('A', [PN.getPipe('a-b'),
                               PN.getPipe('b-e'),
                               PN.getPipe('e-i'),
                               PN.getPipe('h-i'),
                               PN.getPipe('a-h')]))

    # Loop B: top-middle rectangle  b->c->f->e->b
    PN.loops.append(Loop('B', [PN.getPipe('b-c'),
                               PN.getPipe('c-f'),
                               PN.getPipe('e-f'),
                               PN.getPipe('b-e')]))

    # Loop C: top-right rectangle  c->d->g->f->c
    PN.loops.append(Loop('C', [PN.getPipe('c-d'),
                               PN.getPipe('d-g'),
                               PN.getPipe('f-g'),
                               PN.getPipe('c-f')]))

    # Loop D: bottom rectangle  e->f->g->j->i->e
    PN.loops.append(Loop('D', [PN.getPipe('e-f'),
                               PN.getPipe('f-g'),
                               PN.getPipe('g-j'),
                               PN.getPipe('i-j'),
                               PN.getPipe('e-i')]))
    # endregion

    # region solve
    PN.findFlowRates()
    # endregion

    # region output report
    print('=' * 60)
    print('  PIPE NETWORK ANALYSIS – SP 2026 Exam 2, Problem 1')
    print('=' * 60)

    print('\n--- Flow rates and Reynolds numbers ---')
    PN.printPipeFlowRates()

    print('\n--- Check node flow balances (should be ~0) ---')
    PN.printNetNodeFlows()

    print('\n--- Check loop head losses (should be ~0) ---')
    PN.printLoopHeadLoss()

    print('\n--- Head loss in each pipe (inches of water) ---')
    PN.printPipeHeadLosses()

    # Compute and report pressures; node h is the reference at 80 psi
    PN.computePressures(refNode='h', refPressure_psi=80.0)
    print('\n--- Pressure at each node (psi) ---')
    PN.printNodePressures()
    # endregion

# endregion

# region function calls
if __name__ == '__main__':
    main()
# endregion
