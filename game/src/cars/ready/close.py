"""python -I close.py id out.jpg lod view ... : close pictures of a finished car"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import *
i, out, l = sys.argv[1:4]; close(i, json.load(open(HERE + '/../data/' + i + '.json')), out, [eval(v) for v in sys.argv[4:]], int(l))
