"""python -I run.py car [step ...] : one car. Without a step everything; steps are the functions of the car's file"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
m = importlib.import_module(sys.argv[1])
for s in sys.argv[2:] or ['main']: getattr(m, s)()
