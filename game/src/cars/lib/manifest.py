"""python -m lib.manifest : cars/*.json (one per car, by hand) -> assets/cars/cars.json, with the size of each file"""
import json, glob, os
H = os.path.dirname(os.path.abspath(__file__)); A = H + '/../../../assets/cars/'; ORDER = ['ioniq5n', 'fiestast', 'm2', 'golfgti', 'mini', 'e46', 'gt3', 'gryaris', 'clio182', 'typer', 'm3']
L = [json.load(open(f)) for f in glob.glob(H + '/../data/*.json')]; L = [c for c in L if os.path.exists(A + c['id'] + '.glb')]; L.sort(key=lambda c: ORDER.index(c['id']) if c['id'] in ORDER else 99); json.dump(L, open(A + 'cars.json', 'w'), indent=1); print([c['id'] for c in L])
