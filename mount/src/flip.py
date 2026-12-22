import trimesh
for f in ('front_plate','front_pad','rear_plate','rear_pad'):
    m=trimesh.load(f'stl/{f}.stl')
    if abs(m.bounds[0][0])>abs(m.bounds[1][0]): m.vertices=m.vertices*[-1,1,1]; m.invert(); m.export(f'stl/{f}.stl'); print(f,'flipped')
