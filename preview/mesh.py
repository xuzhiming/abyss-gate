"""Snapshot the evaluated Blender mesh in frame 5. Quantize to 1 mm, with indexed triangles."""
import bpy,numpy as np, json,gzip,struct
from pathlib import Path
here=Path(__file__).resolve().parent.parent
s=bpy.context.scene;s.frame_set(5)
dg=bpy.context.evaluated_depsgraph_get()
blocks=[];blob=bytearray()
def put(a):
    blob.extend(a.tobytes())
    blob.extend(bytes((-len(blob))%4))
def read(group,key,width=1,dtype=np.float32):
    a=np.empty(len(group)*width,dtype)
    group.foreach_get(key,a)
    return a.reshape((-1,width)) if width>1 else a
for original in s.objects:
    if original.type!='MESH':continue
    obj=original.evaluated_get(dg); mesh=obj.to_mesh()
    mesh.calc_loop_triangles()
    matids=read(mesh.loop_triangles,'material_index',1,np.int32)
    faces=read(mesh.loop_triangles,'vertices',3,np.int32)
    corners=read(mesh.loop_triangles,'loops',3,np.int32)
    M=np.array(obj.matrix_world)
    points=read(mesh.vertices,'co',3)@M[:3,:3].T+M[:3,3]
    normals=read(mesh.corner_normals,'vector',3)@np.linalg.inv(M[:3,:3])
    normals=np.round(normals*127).clip(-127,127).astype('i1')
    special=mesh.color_attributes.get('Water') or mesh.color_attributes.get('Pigment')
    values=read(special.data,'color',4)[:,:3] if special else None
    regions=[]
    for idx in np.unique(matids):
        mat=mesh.materials[idx]
        take=matids==idx
        v=faces[take].ravel()
        n=normals[corners[take].ravel()]
        key=(v.astype('i8')<<24)+((n[:,0].astype('i8')+127)<<16)+((n[:,1].astype('i8')+127)<<8)+(n[:,2].astype('i8')+127)
        _,first,back=np.unique(key,return_index=True,return_inverse=True)
        length=len(first)
        put(np.rint(points[v[first]]*1000).astype('<i2'))
        put(n[first])
        if special:put(np.round(255*np.sqrt(values[v[first]].clip(0,2)/2)).astype('u1'))
        put(back.astype('<u2' if length<65536 else '<u4'))
        regions.append([mat.name,length,len(v),bool(special)])
    anchor=None
    if original.name.startswith('SM_Column'):anchor=list(obj.location[:2])
    elif original.name.startswith('SM_Tendril') and points[:,2].max()>3:anchor=[np.sign(points[:,0].mean())*6,9]
    pivot=original.parent or original
    door=None
    if 'gate' in pivot:
        door=[pivot['gate'],pivot['wing'],pivot['pose'],*pivot['center'],*pivot.matrix_world.translation[:2]]
    blocks.append([original.name,anchor,regions,door])
    obj.to_mesh_clear()
mats={m.name:[*[round(c,5) for c in m.diffuse_color[:3]],round(m.metallic,3),round(m.roughness,3),m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value] for m in bpy.data.materials}
out=here/'assets'
(out/'scene.json').write_text(json.dumps([mats,blocks],default=float,ensure_ascii=False,separators=(',',':')))
(out/'scene.gz').write_bytes(gzip.compress(blob,compresslevel=5))
print('geometry',len(blocks),len(blob),(out/'scene.gz').stat().st_size)
