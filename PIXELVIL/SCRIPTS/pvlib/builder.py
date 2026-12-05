"""MeshBuilder : assemble des primitives (cubes, cylindres, sphères, prismes)
dans UN maillage multi-matériaux. Base de tous les modèles PIXELVIL."""
import math
import bmesh
import bpy
from mathutils import Matrix, Euler, Vector
from .materials import get_mat


def _mat4(loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    return (Matrix.Translation(Vector(loc)) @ Euler(rot).to_matrix().to_4x4()
            @ Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0)))


class MeshBuilder:
    def __init__(self, base=None):
        self.bm = bmesh.new()
        self.mats = []            # liste de clés / objets matériaux
        self.base = base or Matrix.Identity(4)

    def _idx(self, mat):
        key = mat if isinstance(mat, (str, bpy.types.Material)) else mat
        if key not in self.mats:
            self.mats.append(key)
        return self.mats.index(key)

    def _assign(self, verts, mat, smooth=False):
        idx = self._idx(mat)
        faces = {f for v in verts for f in v.link_faces}
        for f in faces:
            f.material_index = idx
            f.smooth = smooth

    def box(self, size, loc, mat, rot=(0, 0, 0)):
        m = self.base @ _mat4(loc, rot, size)
        r = bmesh.ops.create_cube(self.bm, size=1.0, matrix=m)
        self._assign(r["verts"], mat)

    def cyl(self, r1, r2, depth, loc, mat, segs=8, rot=(0, 0, 0), smooth=False):
        m = self.base @ _mat4(loc, rot)
        r = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=segs,
                                  radius1=r1, radius2=r2, depth=depth, matrix=m)
        self._assign(r["verts"], mat, smooth)

    def sphere(self, radius, loc, mat, scale=(1, 1, 1), subdiv=2, rot=(0, 0, 0), smooth=True):
        m = self.base @ _mat4(loc, rot, scale)
        r = bmesh.ops.create_icosphere(self.bm, subdivisions=subdiv, radius=radius, matrix=m)
        self._assign(r["verts"], mat, smooth)

    def prism(self, w, d, h, loc, mat, rot=(0, 0, 0)):
        """Prisme triangulaire (pignon de toit) : base w (x) * d (y), faîte à hauteur h, le long de y."""
        m = self.base @ _mat4(loc, rot)
        pts = [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (0, -d / 2, h),
               (-w / 2, d / 2, 0), (w / 2, d / 2, 0), (0, d / 2, h)]
        vs = [self.bm.verts.new(m @ Vector(p)) for p in pts]
        for f in ((0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)):
            self.bm.faces.new([vs[i] for i in f])
        self._assign(vs, mat)

    def quad(self, pts, mat):
        vs = [self.bm.verts.new(self.base @ Vector(p)) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = self._idx(mat)
        return f

    def to_mesh(self, name):
        mesh = bpy.data.meshes.new(name)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in self.mats:
            mesh.materials.append(m if isinstance(m, bpy.types.Material) else get_mat(m))
        return mesh


def new_object(name, data, collection, loc=(0, 0, 0), rot_z=0.0, scale=1.0, parent=None):
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = (0, 0, math.radians(rot_z))
    obj.scale = (scale, scale, scale)
    if parent is not None:
        obj.parent = parent
    return obj


def get_collection(name, parent=None):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(col)
    return col
