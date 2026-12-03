"""
============================================================
  ESCAPE PROTOCOL — NAVE LIBERTAS  (v3 — Corredores Ligados)
  Gerador de Ambiente 3D Sci-Fi para Blender

  Como usar:
    1. Abre o Blender (3.6+ ou 4.x)
    2. Vai a Scripting > New
    3. Cola este script e clica em Run Script (▶)

  Layout gerado (baseado no mapa):
    01. Lounge          — Hub central circular (r=4m)
    02. Quarto          — Oeste  (8 × 7 m)   cx=-12
    03. Sala Oxigénio   — Este   (6 × 6 m)   cx=+11
    04. Sala de Peças   — Sul    (6 × 6 m)   cy=-10.5
    05. Sala do Reator  — Sul-Este (7 × 6 m) cx=6.5
    06. Conduta         — Norte, corredor → Cockpit
    07. Cockpit         — Oval, proa da nave  cy=17.5
    08. Duto            — Passagem lateral de manutenção

  CORREDORES (todos com encosto correto às salas e ao Lounge):
    Corr_W  : Lounge ↔ Quarto      x:[-8, -4]  (aberto no Lounge x=-4 e no Quarto x=-8)
    Corr_E  : Lounge ↔ Oxigénio    x:[ 4,  8]  (aberto no Lounge x=+4 e na Oxy x=+8)
    Corr_S  : Lounge ↔ Peças       y:[-7.5,-4] (aberto no Lounge y=-4 e em Peças y=-7.5)
    Conduta : Lounge ↔ Cockpit     y:[ 4, 14]  (encosta ao Cockpit sem lacuna)

  CORREÇÕES v3:
    - Corredores têm tampa de parede final encostada ao Lounge (paredes curtas no extremo do Lounge)
    - Corredores têm tampa de parede final encostada a cada sala (paredes curtas no extremo da sala)
    - Conduta extendida de y=13.5 → y=14.0 para encostar ao Cockpit (cy-ry = 17.5-3.5 = 14.0)
    - Duto de manutenção com parede norte aberta para a Conduta
    - Detalhes de chão e teto nas salas adicionados automaticamente
============================================================
"""

import bpy
import bmesh
import math
from mathutils import Vector

# ============================================================
#  CONSTANTES GLOBAIS
# ============================================================
WALL_THICKNESS  = 0.15   # espessura das paredes (m)
ROOM_HEIGHT     = 3.0    # altura padrão das salas (m)
CORRIDOR_HEIGHT = 2.6    # altura dos corredores (m)
DOOR_WIDTH      = 1.8    # largura das portas (m)
DOOR_HEIGHT     = 2.4    # altura das portas (m)

# Posições chave do layout (calculadas uma vez para consistência total)
LOUNGE_R   = 4.0      # raio do lounge

Q_CX       = -(LOUNGE_R + 4.0 + 4.0)   # -12.0  centro Quarto
O_CX       =  (LOUNGE_R + 4.0 + 3.0)   # +11.0  centro Oxigénio
P_CY       = -(LOUNGE_R + 3.5 + 3.0)   # -10.5  centro Peças
R_CX       = 3.0 + 3.5                  #  +6.5  centro Reator

# Bordas dos corredores (garantem encosto perfeito)
CORR_W_X1  = Q_CX + 4.0                 # -8.0  parede E do Quarto = W do corredor
CORR_W_X2  = -LOUNGE_R                  # -4.0  bordo W do Lounge = E do corredor
CORR_E_X1  =  LOUNGE_R                  # +4.0  bordo E do Lounge = W do corredor
CORR_E_X2  = O_CX - 3.0                 # +8.0  parede W da Oxy = E do corredor
CORR_S_Y1  = -LOUNGE_R                  # -4.0  bordo S do Lounge = N do corredor
CORR_S_Y2  = P_CY + 3.0                 # -7.5  parede N de Peças = S do corredor
CONDUTA_Y1 =  LOUNGE_R                  # +4.0  bordo N do Lounge
CONDUTA_Y2 = 17.5 - 3.5                 # +14.0 bordo S do Cockpit  (cy - ry)
COCKPIT_CY = 17.5                       # centro Y do Cockpit

# Larguras dos corredores
CORR_W_W   = 4.0
CORR_E_W   = 4.0
CORR_S_W   = 2.0
CONDUTA_W  = 2.2
DUCT_W     = 1.2


# ============================================================
#  1. LIMPAR CENA
# ============================================================
def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for block in (bpy.data.materials, bpy.data.meshes,
                  bpy.data.lights, bpy.data.cameras):
        for item in list(block):
            block.remove(item)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)


# ============================================================
#  2. MATERIAIS SCI-FI
# ============================================================
def create_materials():

    def principled(name, base, metallic=0.85, rough=0.35,
                   em_color=None, em_strength=0.0, alpha=1.0):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out  = nt.nodes.new('ShaderNodeOutputMaterial')
        bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
        bsdf.inputs['Base Color'].default_value  = (*base, alpha)
        bsdf.inputs['Metallic'].default_value    = metallic
        bsdf.inputs['Roughness'].default_value   = rough
        if em_color:
            try:
                bsdf.inputs['Emission Color'].default_value    = (*em_color, 1.0)
                bsdf.inputs['Emission Strength'].default_value = em_strength
            except KeyError:
                bsdf.inputs['Emission'].default_value = (*em_color, 1.0)
        nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
        if alpha < 1.0:
            mat.blend_method = 'BLEND'
        return mat

    def emissive(name, color, strength=5.0):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        em  = nt.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value    = (*color, 1.0)
        em.inputs['Strength'].default_value = strength
        nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
        return mat

    M = {}
    M['wall']     = principled('MAT_Wall',     (0.04, 0.05, 0.07), metallic=0.85, rough=0.45)
    M['floor']    = principled('MAT_Floor',    (0.03, 0.04, 0.06), metallic=0.90, rough=0.30)
    M['ceiling']  = principled('MAT_Ceiling',  (0.03, 0.04, 0.05), metallic=0.90, rough=0.40)
    M['pipe']     = principled('MAT_Pipe',     (0.12, 0.13, 0.16), metallic=1.00, rough=0.15)
    M['panel']    = principled('MAT_Panel',    (0.07, 0.08, 0.11), metallic=0.65, rough=0.55)
    M['dark']     = principled('MAT_Dark',     (0.02, 0.02, 0.03), metallic=0.50, rough=0.60)
    M['glass']    = principled('MAT_Glass',    (0.05, 0.15, 0.35), metallic=0.00,
                                rough=0.02, alpha=0.25)
    M['em_blue']   = emissive('MAT_Em_Blue',   (0.10, 0.45, 1.00), strength=5.0)
    M['em_cyan']   = emissive('MAT_Em_Cyan',   (0.00, 0.85, 0.75), strength=4.5)
    M['em_green']  = emissive('MAT_Em_Green',  (0.00, 1.00, 0.25), strength=4.5)
    M['em_red']    = emissive('MAT_Em_Red',    (1.00, 0.08, 0.02), strength=5.0)
    M['em_orange'] = emissive('MAT_Em_Orange', (1.00, 0.35, 0.00), strength=4.0)
    M['em_yellow'] = emissive('MAT_Em_Yellow', (1.00, 0.85, 0.00), strength=3.5)
    M['em_white']  = emissive('MAT_Em_White',  (0.90, 0.95, 1.00), strength=6.0)
    return M


# ============================================================
#  3. UTILITÁRIOS DE COLEÇÃO
# ============================================================
def make_col(name, parent=None):
    col = bpy.data.collections.new(name)
    (parent if parent else bpy.context.scene.collection).children.link(col)
    return col


def link_obj(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def scene_link(obj):
    bpy.context.scene.collection.objects.link(obj)


# ============================================================
#  4. PRIMITIVAS DE GEOMETRIA
# ============================================================
def make_plane(name, col, M_key, M, cx, cy, cz, sx, sy, flip_normals=False):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(cx, cy, cz))
    obj = bpy.context.object
    obj.name = name
    obj.scale = (sx * 2, sy * 2, 1)
    bpy.ops.object.transform_apply(scale=True)
    if flip_normals:
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.flip_normals()
        bpy.ops.object.mode_set(mode='OBJECT')
    obj.data.materials.append(M[M_key])
    link_obj(obj, col)
    return obj


def make_wall_segment(name, col, M, verts_local, mat_key,
                      loc=(0, 0, 0), rot_z=0.0):
    mesh = bpy.data.meshes.new(name + '_mesh')
    obj  = bpy.data.objects.new(name, mesh)
    bm   = bmesh.new()
    vs   = [bm.verts.new(v) for v in verts_local]
    bm.faces.new(vs)
    bm.to_mesh(mesh)
    bm.free()
    mesh.validate()
    obj.location         = loc
    obj.rotation_euler.z = rot_z
    obj.data.materials.append(M[mat_key])
    scene_link(obj)
    link_obj(obj, col)
    return obj


def make_box(name, col, M, mat_key, cx, cy, cz, sx, sy, sz):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, cz))
    obj = bpy.context.object
    obj.name = name
    obj.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(M[mat_key])
    link_obj(obj, col)
    return obj


def make_cylinder(name, col, M, mat_key, cx, cy, cz, radius, depth, verts=12):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=verts, radius=radius, depth=depth, location=(cx, cy, cz))
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(M[mat_key])
    link_obj(obj, col)
    return obj


def make_sphere(name, col, M, mat_key, cx, cy, cz, radius):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=(cx, cy, cz))
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(M[mat_key])
    link_obj(obj, col)
    return obj


def make_torus(name, col, M, mat_key, cx, cy, cz, r_major, r_minor, segs=16):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=r_major, minor_radius=r_minor,
        major_segments=segs, minor_segments=8,
        location=(cx, cy, cz))
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(M[mat_key])
    link_obj(obj, col)
    return obj


def add_area_light(name, col, cx, cy, cz,
                   energy=200, color=(0.5, 0.7, 1.0),
                   size=2.0, size_y=None, rot_x=math.pi):
    bpy.ops.object.light_add(type='AREA', location=(cx, cy, cz))
    obj = bpy.context.object
    obj.name = name
    obj.data.energy  = energy
    obj.data.color   = color
    obj.data.size    = size
    obj.data.size_y  = size_y if size_y else size
    obj.rotation_euler.x = rot_x
    link_obj(obj, col)
    return obj


def add_point_light(name, col, cx, cy, cz, energy=80, color=(1.0, 0.5, 0.2)):
    bpy.ops.object.light_add(type='POINT', location=(cx, cy, cz))
    obj = bpy.context.object
    obj.name = name
    obj.data.energy = energy
    obj.data.color  = color
    obj.data.shadow_soft_size = 0.3
    link_obj(obj, col)
    return obj


def add_pipe_obj(name, col, M, start, end, radius=0.06):
    sv = Vector(start)
    ev = Vector(end)
    mid    = (sv + ev) / 2
    length = (ev - sv).length
    direc  = (ev - sv).normalized()
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=8, radius=radius, depth=length, location=mid)
    obj = bpy.context.object
    obj.name = name
    up = Vector((0, 0, 1))
    rot_axis = up.cross(direc)
    if rot_axis.length > 0.001:
        angle = math.acos(max(-1.0, min(1.0, up.dot(direc))))
        obj.rotation_mode = 'AXIS_ANGLE'
        obj.rotation_axis_angle = (angle, *rot_axis.normalized())
    elif direc.z < 0:
        obj.rotation_euler.x = math.pi
    obj.data.materials.append(M['pipe'])
    link_obj(obj, col)
    return obj


# ============================================================
#  5. PAREDE COM ABERTURA DE PORTA
# ============================================================
def build_wall_with_door(name, col, M, mat_key,
                         wall_half, wall_height, door_offset,
                         loc, rot_z, has_door):
    H  = wall_height
    WH = wall_half
    DW = DOOR_WIDTH  / 2
    DH = DOOR_HEIGHT
    OFF = door_offset

    if not has_door:
        verts = [(-WH, 0, 0), (WH, 0, 0), (WH, 0, H), (-WH, 0, H)]
        make_wall_segment(name, col, M, verts, mat_key, loc, rot_z)
    else:
        dl = OFF - DW
        dr = OFF + DW

        if dl > -WH:
            make_wall_segment(f"{name}_L", col, M,
                              [(-WH,0,0),(dl,0,0),(dl,0,H),(-WH,0,H)],
                              mat_key, loc, rot_z)
        if dr < WH:
            make_wall_segment(f"{name}_R", col, M,
                              [(dr,0,0),(WH,0,0),(WH,0,H),(dr,0,H)],
                              mat_key, loc, rot_z)
        make_wall_segment(f"{name}_Top", col, M,
                          [(dl,0,DH),(dr,0,DH),(dr,0,H),(dl,0,H)],
                          mat_key, loc, rot_z)
        # Aro emissivo da porta
        make_wall_segment(f"{name}_DoorL_Em", col, M,
                          [(dl-0.05,0,0),(dl,0,0),(dl,0,DH),(dl-0.05,0,DH)],
                          'em_blue', loc, rot_z)
        make_wall_segment(f"{name}_DoorR_Em", col, M,
                          [(dr,0,0),(dr+0.05,0,0),(dr+0.05,0,DH),(dr,0,DH)],
                          'em_blue', loc, rot_z)
        make_wall_segment(f"{name}_DoorTop_Em", col, M,
                          [(dl-0.05,0,DH-0.05),(dr+0.05,0,DH-0.05),
                           (dr+0.05,0,DH),(dl-0.05,0,DH)],
                          'em_blue', loc, rot_z)


# ============================================================
#  6. SALA RETANGULAR GENÉRICA
# ============================================================
def create_box_room(room_name, col, M,
                    cx, cy,
                    width, depth, height,
                    doors=None,
                    accent='em_blue',
                    light_energy=250,
                    light_color=(0.5, 0.7, 1.0)):
    doors = doors or []
    HW = width / 2
    HD = depth / 2

    def has_door_on(side):
        return any(d['side'] == side for d in doors)

    def door_off(side):
        for d in doors:
            if d['side'] == side:
                return d.get('offset', 0.0)
        return 0.0

    make_plane(f"{room_name}_Floor",   col, 'floor',   M, cx, cy, 0,      HW, HD)
    make_plane(f"{room_name}_Ceiling", col, 'ceiling', M, cx, cy, height, HW, HD, flip_normals=True)
    make_plane(f"{room_name}_CeilStrip", col, accent,  M,
               cx, cy, height - 0.008,
               min(HW, HD) * 0.6, 0.1, flip_normals=True)

    build_wall_with_door(f"{room_name}_Wall_N", col, M, 'wall',
        HW, height, door_off('N'), loc=(cx, cy + HD, 0), rot_z=0,          has_door=has_door_on('N'))
    build_wall_with_door(f"{room_name}_Wall_S", col, M, 'wall',
        HW, height, door_off('S'), loc=(cx, cy - HD, 0), rot_z=math.pi,    has_door=has_door_on('S'))
    build_wall_with_door(f"{room_name}_Wall_E", col, M, 'wall',
        HD, height, door_off('E'), loc=(cx + HW, cy, 0), rot_z=-math.pi/2, has_door=has_door_on('E'))
    build_wall_with_door(f"{room_name}_Wall_W", col, M, 'wall',
        HD, height, door_off('W'), loc=(cx - HW, cy, 0), rot_z=math.pi/2,  has_door=has_door_on('W'))

    # Faixas emissivas nas paredes
    strip_h = 0.06
    for sy, rot in [(cy + HD - 0.01, 0), (cy - HD + 0.01, math.pi)]:
        make_wall_segment(f"{room_name}_WallStrip_NS", col, M,
                          [(-HW*0.8, 0, height-strip_h*2),
                           ( HW*0.8, 0, height-strip_h*2),
                           ( HW*0.8, 0, height-strip_h),
                           (-HW*0.8, 0, height-strip_h)],
                          accent, (cx, sy, 0), rot)
    for sx, rot in [(cx + HW - 0.01, -math.pi/2), (cx - HW + 0.01, math.pi/2)]:
        make_wall_segment(f"{room_name}_WallStrip_EW", col, M,
                          [(-HD*0.8, 0, height-strip_h*2),
                           ( HD*0.8, 0, height-strip_h*2),
                           ( HD*0.8, 0, height-strip_h),
                           (-HD*0.8, 0, height-strip_h)],
                          accent, (sx, cy, 0), rot)

    add_area_light(f"{room_name}_Light", col,
                   cx, cy, height - 0.08,
                   energy=light_energy, color=light_color,
                   size=min(width, depth) * 0.5)


# ============================================================
#  7. CORREDOR RETANGULAR — com paredes de extremidade abertas
#     para se encostarem ao Lounge ou às salas sem lacuna
# ============================================================
def create_corridor(name, col, M, cx, cy, cw, cd, h, accent='em_blue',
                    open_ends=None):
    """
    open_ends: lista de lados que NÃO têm parede terminal
               (porque encostam ao Lounge circular ou a outra sala).
               Ex: ['N','S'] → não cria paredes nas extremidades norte e sul.
               Valores possíveis: 'N','S','E','W'
    Por padrão todos os extremos são fechados com parede simples.
    """
    if open_ends is None:
        open_ends = []

    HW = cw / 2
    HD = cd / 2

    make_plane(f"{name}_Floor",   col, 'floor',   M, cx, cy, 0, HW, HD)
    make_plane(f"{name}_Ceiling", col, 'ceiling', M, cx, cy, h, HW, HD,
               flip_normals=True)

    strip_h = 0.06

    if cw <= cd:
        # Corredor longo no eixo Y → paredes laterais E e W
        for sx, rz in [(cx + HW, -math.pi/2), (cx - HW, math.pi/2)]:
            make_wall_segment(f"{name}_Wall_Side", col, M,
                              [(-HD, 0, 0), (HD, 0, 0), (HD, 0, h), (-HD, 0, h)],
                              'wall', (sx, cy, 0), rz)
            make_wall_segment(f"{name}_WallStrip_Side", col, M,
                              [(-HD*0.85, 0, h-strip_h*2),
                               ( HD*0.85, 0, h-strip_h*2),
                               ( HD*0.85, 0, h-strip_h),
                               (-HD*0.85, 0, h-strip_h)],
                              accent, (sx, cy, 0), rz)
        # Paredes de topo N e S (apenas se não estiver aberta)
        if 'N' not in open_ends:
            make_wall_segment(f"{name}_Wall_N", col, M,
                              [(-HW, 0, 0), (HW, 0, 0), (HW, 0, h), (-HW, 0, h)],
                              'wall', (cx, cy + HD, 0), 0)
        if 'S' not in open_ends:
            make_wall_segment(f"{name}_Wall_S", col, M,
                              [(-HW, 0, 0), (HW, 0, 0), (HW, 0, h), (-HW, 0, h)],
                              'wall', (cx, cy - HD, 0), math.pi)
    else:
        # Corredor longo no eixo X → paredes laterais N e S
        for sy, rz in [(cy + HD, 0), (cy - HD, math.pi)]:
            make_wall_segment(f"{name}_Wall_Side", col, M,
                              [(-HW, 0, 0), (HW, 0, 0), (HW, 0, h), (-HW, 0, h)],
                              'wall', (cx, sy, 0), rz)
            make_wall_segment(f"{name}_WallStrip_Side", col, M,
                              [(-HW*0.85, 0, h-strip_h*2),
                               ( HW*0.85, 0, h-strip_h*2),
                               ( HW*0.85, 0, h-strip_h),
                               (-HW*0.85, 0, h-strip_h)],
                              accent, (cx, sy, 0), rz)
        # Paredes de topo E e W
        if 'E' not in open_ends:
            make_wall_segment(f"{name}_Wall_E", col, M,
                              [(-HD, 0, 0), (HD, 0, 0), (HD, 0, h), (-HD, 0, h)],
                              'wall', (cx + HW, cy, 0), -math.pi/2)
        if 'W' not in open_ends:
            make_wall_segment(f"{name}_Wall_W", col, M,
                              [(-HD, 0, 0), (HD, 0, 0), (HD, 0, h), (-HD, 0, h)],
                              'wall', (cx - HW, cy, 0), math.pi/2)

    # Faixa emissiva no teto
    make_plane(f"{name}_CeilStrip", col, accent, M,
               cx, cy, h - 0.008,
               min(HW, HD) * 0.7, max(HW, HD) * 0.65, flip_normals=True)

    add_area_light(f"{name}_Light", col, cx, cy, h - 0.1,
                   energy=150, color=(0.5, 0.7, 1.0),
                   size=cw * 0.6, size_y=cd * 0.7)


# ============================================================
#  8. LOUNGE — HUB CENTRAL CIRCULAR
# ============================================================
def create_lounge(col, M):
    h    = ROOM_HEIGHT + 0.5
    r    = LOUNGE_R
    segs = 32
    DW   = CORR_W_W / 2     # meia-largura corredor W
    DE   = CORR_E_W / 2     # meia-largura corredor E
    DS   = CORR_S_W / 2     # meia-largura corredor S
    DC   = CONDUTA_W / 2    # meia-largura conduta

    # Chão circular
    bpy.ops.mesh.primitive_circle_add(
        vertices=segs, radius=r, fill_type='NGON', location=(0, 0, 0))
    fl = bpy.context.object; fl.name = "Lounge_Floor"
    fl.data.materials.append(M['floor'])
    link_obj(fl, col)

    # Teto circular
    bpy.ops.mesh.primitive_circle_add(
        vertices=segs, radius=r, fill_type='NGON', location=(0, 0, h))
    ce = bpy.context.object; ce.name = "Lounge_Ceiling"
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.flip_normals()
    bpy.ops.object.mode_set(mode='OBJECT')
    ce.data.materials.append(M['ceiling'])
    link_obj(ce, col)

    # Cilindro de paredes com aberturas manuais por bmesh
    # Usamos o cilindro base e apagamos as tampas
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=segs, radius=r, depth=h, location=(0, 0, h/2))
    walls = bpy.context.object; walls.name = "Lounge_Walls"
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(walls.data)
    for f in bm.faces:
        f.select = abs(f.normal.z) > 0.9
    bmesh.update_edit_mesh(walls.data)
    bpy.ops.mesh.delete(type='FACE')
    bpy.ops.object.mode_set(mode='OBJECT')
    walls.data.materials.append(M['wall'])
    link_obj(walls, col)

    # ── Aberturas nas paredes do Lounge para cada corredor ──────────────────
    # Em vez de cortar geometria (complexo em Blender via script),
    # colocamos painéis opacos nas paredes exceto na zona das aberturas.
    # As 4 aberturas têm a mesma altura que CORRIDOR_HEIGHT.
    open_h = CORRIDOR_HEIGHT
    gap = 0.15  # folga visual
    panel_h = h - open_h

    # Abertura W (Corr_W): x=-r, centrada em y=0, largura=CORR_W_W
    _add_lounge_wall_caps(col, M, r, h, open_h, panel_h,
                          angle_center=math.pi, half_width=DW, name_pfx="Lounge_Open_W")
    # Abertura E (Corr_E): x=+r, centrada em y=0, largura=CORR_E_W
    _add_lounge_wall_caps(col, M, r, h, open_h, panel_h,
                          angle_center=0,         half_width=DE, name_pfx="Lounge_Open_E")
    # Abertura S (Corr_S): y=-r, centrada em x=0, largura=CORR_S_W
    _add_lounge_wall_caps(col, M, r, h, open_h, panel_h,
                          angle_center=-math.pi/2, half_width=DS, name_pfx="Lounge_Open_S")
    # Abertura N (Conduta): y=+r, centrada em x=0, largura=CONDUTA_W
    _add_lounge_wall_caps(col, M, r, h, open_h, panel_h,
                          angle_center=math.pi/2,  half_width=DC, name_pfx="Lounge_Open_N")

    # Aros emissivos das aberturas
    for angle, hw, pfx in [
        (math.pi,     DW, "Lounge_Arch_W"),
        (0,           DE, "Lounge_Arch_E"),
        (-math.pi/2,  DS, "Lounge_Arch_S"),
        (math.pi/2,   DC, "Lounge_Arch_N"),
    ]:
        nx = math.cos(angle)
        ny = math.sin(angle)
        # Ponto tangencial na circunferência
        tx = -ny  # tangente perpendicular
        ty =  nx
        mid_x = nx * (r - 0.04)
        mid_y = ny * (r - 0.04)
        # Lintel acima da abertura
        lw = hw
        lh = 0.08
        make_wall_segment(f"{pfx}_Lintel", col, M,
                          [(-lw, 0, open_h), (lw, 0, open_h),
                           (lw, 0, open_h + lh), (-lw, 0, open_h + lh)],
                          'em_blue', (mid_x, mid_y, 0),
                          rot_z=math.atan2(ny, nx) + math.pi/2)

    # Anéis emissivos
    make_torus("Lounge_GlowRing_Outer", col, M, 'em_cyan', 0, 0, h - 0.12,
               r * 0.82, 0.045, segs=segs)
    make_torus("Lounge_GlowRing_Inner", col, M, 'em_blue', 0, 0, h - 0.12,
               r * 0.5,  0.03,  segs=segs)
    make_torus("Lounge_FloorRing", col, M, 'em_cyan', 0, 0, 0.06,
               r - 0.05, 0.04, segs=segs)

    # Mesa holográfica
    make_cylinder("Lounge_Table_Top",  col, M, 'panel',   0, 0, 0.9,  0.85, 0.06, verts=16)
    make_cylinder("Lounge_Table_Leg",  col, M, 'pipe',    0, 0, 0.45, 0.06, 0.9,  verts=8)
    make_cylinder("Lounge_Table_Base", col, M, 'dark',    0, 0, 0.05, 0.55, 0.1,  verts=16)
    make_torus("Lounge_Table_Ring", col, M, 'em_cyan', 0, 0, 0.94, 0.78, 0.025, segs=24)
    make_sphere("Lounge_Holo_Core", col, M, 'em_blue', 0, 0, 1.3, 0.12)
    add_point_light("Lounge_Holo_Light", col, 0, 0, 1.3, energy=40, color=(0.2, 0.5, 1.0))

    add_area_light("Lounge_Light", col, 0, 0, h - 0.1,
                   energy=300, color=(0.4, 0.65, 1.0), size=r * 1.1)


def _add_lounge_wall_caps(col, M, r, h, open_h, panel_h,
                          angle_center, half_width, name_pfx):
    """
    Adiciona painéis de parede acima da abertura do Lounge circular,
    para simular uma parede com janela/porta rectangular.
    """
    # Painel horizontal acima da abertura (do teto até open_h)
    # Plano tangente ao ângulo dado
    nx = math.cos(angle_center)
    ny = math.sin(angle_center)
    mid_x = nx * (r - 0.05)
    mid_y = ny * (r - 0.05)
    rot_z = math.atan2(ny, nx) + math.pi / 2

    # Painel superior (acima da abertura)
    if panel_h > 0.02:
        make_wall_segment(f"{name_pfx}_Top", col, M,
                          [(-half_width, 0, open_h), (half_width, 0, open_h),
                           (half_width, 0, h), (-half_width, 0, h)],
                          'wall', (mid_x, mid_y, 0), rot_z)


# ============================================================
#  9. COCKPIT — OVAL (proa da nave)
# ============================================================
def create_cockpit(col, M, cx=0.0, cy=COCKPIT_CY):
    h  = 2.8
    rx = 4.5
    ry = 3.5
    segs = 32

    bpy.ops.mesh.primitive_circle_add(
        vertices=segs, radius=1, fill_type='NGON', location=(cx, cy, 0))
    fl = bpy.context.object; fl.name = "Cockpit_Floor"
    fl.scale = (rx, ry, 1)
    bpy.ops.object.transform_apply(scale=True)
    fl.data.materials.append(M['floor'])
    link_obj(fl, col)

    bpy.ops.mesh.primitive_circle_add(
        vertices=segs, radius=1, fill_type='NGON', location=(cx, cy, h))
    ce = bpy.context.object; ce.name = "Cockpit_Ceiling"
    ce.scale = (rx, ry, 1)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.flip_normals()
    bpy.ops.object.mode_set(mode='OBJECT')
    ce.data.materials.append(M['ceiling'])
    link_obj(ce, col)

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=segs, radius=1, depth=h, location=(cx, cy, h/2))
    walls = bpy.context.object; walls.name = "Cockpit_Walls"
    walls.scale = (rx, ry, 1)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(walls.data)
    for f in bm.faces:
        f.select = abs(f.normal.z) > 0.9
    bmesh.update_edit_mesh(walls.data)
    bpy.ops.mesh.delete(type='FACE')
    bpy.ops.object.mode_set(mode='OBJECT')
    walls.data.materials.append(M['wall'])
    link_obj(walls, col)

    # Parede sul do Cockpit com abertura para a Conduta
    # (a Conduta tem cw=2.2, centrada em x=0)
    DC = CONDUTA_W / 2
    south_y = cy - ry + 0.05
    H_ck = h
    DH   = CORRIDOR_HEIGHT

    # Parede sul: segmento esquerdo
    make_wall_segment("Cockpit_Wall_S_L", col, M,
                      [(-rx*0.9, 0, 0), (-DC, 0, 0), (-DC, 0, H_ck), (-rx*0.9, 0, H_ck)],
                      'wall', (cx, south_y, 0), 0)
    # Parede sul: segmento direito
    make_wall_segment("Cockpit_Wall_S_R", col, M,
                      [(DC, 0, 0), (rx*0.9, 0, 0), (rx*0.9, 0, H_ck), (DC, 0, H_ck)],
                      'wall', (cx, south_y, 0), 0)
    # Parede sul: painel acima da abertura
    make_wall_segment("Cockpit_Wall_S_Top", col, M,
                      [(-DC, 0, DH), (DC, 0, DH), (DC, 0, H_ck), (-DC, 0, H_ck)],
                      'wall', (cx, south_y, 0), 0)
    # Aro emissivo
    make_wall_segment("Cockpit_Wall_S_Arch", col, M,
                      [(-DC-0.05, 0, DH-0.05), (DC+0.05, 0, DH-0.05),
                       (DC+0.05, 0, DH), (-DC-0.05, 0, DH)],
                      'em_blue', (cx, south_y, 0), 0)

    # Janela frontal panorâmica
    make_plane("Cockpit_Window", col, 'glass', M,
               cx, cy + ry - 0.08, h * 0.55,
               rx * 0.65, 1, flip_normals=False)
    win = bpy.context.active_object
    if win:
        win.rotation_euler.x = math.pi / 2

    # Consoles
    make_box("Cockpit_Console_Main",  col, M, 'panel',
             cx, cy + ry * 0.3, 0.55, rx*0.65, 0.45, 0.55)
    make_box("Cockpit_Console_Left",  col, M, 'panel',
             cx - rx*0.45, cy, 0.5, 0.4, ry*0.5, 0.5)
    make_box("Cockpit_Console_Right", col, M, 'panel',
             cx + rx*0.45, cy, 0.5, 0.4, ry*0.5, 0.5)

    # Faixas dos consoles
    for cx_s, cy_s, rz_s in [
        (cx,          cy + ry*0.3 + 0.3, 0),
        (cx - rx*0.45 - 0.21, cy, math.pi/2),
        (cx + rx*0.45 + 0.21, cy, math.pi/2),
    ]:
        bpy.ops.mesh.primitive_plane_add(location=(cx_s, cy_s, 0.88))
        cs = bpy.context.object; cs.name = "Cockpit_ConsoleStrip"
        cs.scale = (rx*0.6/2 if rz_s == 0 else 0.02,
                    0.02      if rz_s == 0 else ry*0.5/2, 1)
        bpy.ops.object.transform_apply(scale=True)
        cs.rotation_euler.x = math.pi / 2
        cs.rotation_euler.z = rz_s
        cs.data.materials.append(M['em_blue'])
        link_obj(cs, col)

    make_box("Cockpit_Chair_Seat", col, M, 'dark', cx, cy, 0.5, 0.55, 0.55, 0.1)
    make_box("Cockpit_Chair_Back", col, M, 'dark', cx, cy - 0.25, 0.85, 0.5, 0.1, 0.7)

    make_plane("Cockpit_Display", col, 'em_blue', M,
               cx, cy + ry - 0.1, h * 0.85,
               rx * 0.5, 1, flip_normals=False)
    disp = bpy.context.active_object
    if disp:
        disp.rotation_euler.x = math.pi / 2

    make_plane("Cockpit_CeilStrip", col, 'em_blue', M,
               cx, cy, h - 0.008, rx*0.5, ry*0.6, flip_normals=True)
    add_area_light("Cockpit_Light", col, cx, cy, h - 0.1,
                   energy=150, color=(0.35, 0.55, 1.0),
                   size=rx * 0.8, size_y=ry * 0.8)


# ============================================================
#  10. CONDUTA — CORREDOR NORTE (Lounge → Cockpit, sem lacunas)
# ============================================================
def create_conduit(col, M):
    """
    Conduta de y=CONDUTA_Y1 (=4.0, bordo N do Lounge)
              a y=CONDUTA_Y2 (=14.0, bordo S do Cockpit).
    Extremos: aberto em S (encosta ao Lounge) e aberto em N (encosta ao Cockpit).
    """
    cx     = 0.0
    cw     = CONDUTA_W
    y1     = CONDUTA_Y1
    y2     = CONDUTA_Y2
    cd     = y2 - y1         # comprimento total = 10.0
    cy     = (y1 + y2) / 2   # centro = 9.0
    h      = ROOM_HEIGHT
    HW     = cw / 2
    HD     = cd / 2

    # Chão e teto
    make_plane("Conduta_Floor",   col, 'floor',   M, cx, cy, 0, HW, HD)
    make_plane("Conduta_Ceiling", col, 'ceiling', M, cx, cy, h, HW, HD, flip_normals=True)

    # Paredes laterais (E e W) — comprimento total sem aberturas
    strip_h = 0.06
    for sx, rz in [(cx + HW, -math.pi/2), (cx - HW, math.pi/2)]:
        make_wall_segment("Conduta_Wall_Side", col, M,
                          [(-HD, 0, 0), (HD, 0, 0), (HD, 0, h), (-HD, 0, h)],
                          'wall', (sx, cy, 0), rz)
        make_wall_segment("Conduta_WallStrip_Side", col, M,
                          [(-HD*0.9, 0, h-strip_h*2),
                           ( HD*0.9, 0, h-strip_h*2),
                           ( HD*0.9, 0, h-strip_h),
                           (-HD*0.9, 0, h-strip_h)],
                          'em_blue', (sx, cy, 0), rz)

    # Sem paredes de topo (N e S abertos — encostam ao Lounge e ao Cockpit)

    # Faixa emissiva no teto
    make_plane("Conduta_CeilStrip", col, 'em_blue', M,
               cx, cy, h - 0.008, HW * 0.7, HD * 0.9, flip_normals=True)

    # Tubagem nas paredes laterais
    for side_x in [cx - HW + 0.12, cx + HW - 0.12]:
        for i in range(4):
            py = y1 + (i + 0.5) * (cd / 4)
            make_cylinder(f"Conduta_Pipe_{int(side_x*10)}_{i}", col, M, 'pipe',
                          side_x, py, h * 0.65, 0.06, cd/4 * 0.88, verts=8)

    add_area_light("Conduta_Light", col, cx, cy, h - 0.1,
                   energy=120, color=(0.4, 0.65, 1.0),
                   size=cw * 0.6, size_y=cd * 0.8)


# ============================================================
#  11. DUTO DE MANUTENÇÃO LATERAL
# ============================================================
def create_maintenance_duct(col, M):
    """
    Duto cx=2.3, de y=CONDUTA_Y1+1.5 a y=CONDUTA_Y1+6.5.
    Abertura na parede W para ligar à Conduta (x=CONDUTA_W/2=1.1).
    """
    cx       = 2.3 + DUCT_W / 2 + CONDUTA_W / 2   # centro X do duto
    cy_start = CONDUTA_Y1 + 1.5
    cy_end   = CONDUTA_Y1 + 6.5
    dw       = DUCT_W
    dh       = 1.8
    cd       = cy_end - cy_start
    cy       = (cy_start + cy_end) / 2
    HW       = dw / 2
    HD       = cd / 2

    make_plane("Duct_Floor",   col, 'floor',   M, cx, cy, 0,  HW, HD)
    make_plane("Duct_Ceiling", col, 'ceiling', M, cx, cy, dh, HW, HD, flip_normals=True)

    # Parede E
    make_wall_segment("Duct_Wall_E", col, M,
                      [(-HD, 0, 0), (HD, 0, 0), (HD, 0, dh), (-HD, 0, dh)],
                      'wall', (cx + HW, cy, 0), -math.pi/2)
    # Parede N (topo)
    make_wall_segment("Duct_Wall_N", col, M,
                      [(-HW, 0, 0), (HW, 0, 0), (HW, 0, dh), (-HW, 0, dh)],
                      'wall', (cx, cy + HD, 0), 0)
    # Parede S (fundo)
    make_wall_segment("Duct_Wall_S", col, M,
                      [(-HW, 0, 0), (HW, 0, 0), (HW, 0, dh), (-HW, 0, dh)],
                      'wall', (cx, cy - HD, 0), math.pi)

    # Parede W com abertura (encosta à Conduta)
    DW_d = DUCT_W * 0.7
    DH_d = dh * 0.85
    dl   = -DW_d / 2
    dr   =  DW_d / 2
    west_x = cx - HW
    # Segmentos em volta da abertura (esq / dir / topo)
    if dl > -HW:
        make_wall_segment("Duct_Wall_W_L", col, M,
                          [(-HW, 0, 0), (dl, 0, 0), (dl, 0, dh), (-HW, 0, dh)],
                          'wall', (west_x, cy, 0), math.pi/2)
    if dr < HW:
        make_wall_segment("Duct_Wall_W_R", col, M,
                          [(dr, 0, 0), (HW, 0, 0), (HW, 0, dh), (dr, 0, dh)],
                          'wall', (west_x, cy, 0), math.pi/2)
    make_wall_segment("Duct_Wall_W_Top", col, M,
                      [(dl, 0, DH_d), (dr, 0, DH_d), (dr, 0, dh), (dl, 0, dh)],
                      'wall', (west_x, cy, 0), math.pi/2)
    # Aro laranja de manutenção
    make_wall_segment("Duct_Arch_Em", col, M,
                      [(dl-0.04, 0, DH_d-0.04), (dr+0.04, 0, DH_d-0.04),
                       (dr+0.04, 0, DH_d), (dl-0.04, 0, DH_d)],
                      'em_orange', (west_x, cy, 0), math.pi/2)

    # Faixa no teto
    make_plane("Duct_CeilStrip", col, 'em_orange', M,
               cx, cy, dh - 0.005, HW * 0.6, HD * 0.7, flip_normals=True)

    # Grade de ventilação
    make_box("Duct_Grate", col, M, 'dark', cx, cy + HD - 0.03, dh/2, dw*0.9, 0.03, dh*0.8)

    add_area_light("Duct_Light", col, cx, cy, dh - 0.1,
                   energy=80, color=(1.0, 0.6, 0.2), size=dw * 0.5, size_y=cd * 0.6)


# ============================================================
#  12–15. DETALHES DAS SALAS (mantidos do original)
# ============================================================
def add_oxygen_details(col, M, cx, cy):
    h  = ROOM_HEIGHT
    hw = 3.0
    for i, (tx, ty) in enumerate([
        (cx - hw + 0.4, cy + 2.0),
        (cx - hw + 0.4, cy + 0.0),
        (cx - hw + 0.4, cy - 2.0),
    ]):
        make_cylinder(f"Oxy_Tank_{i}",  col, M, 'wall',     tx, ty, 1.2,  0.35, 2.4, verts=12)
        make_cylinder(f"Oxy_Cap_T_{i}", col, M, 'pipe',     tx, ty, 2.45, 0.35, 0.1, verts=12)
        make_cylinder(f"Oxy_Cap_B_{i}", col, M, 'pipe',     tx, ty, 0.05, 0.35, 0.1, verts=12)
        make_torus   (f"Oxy_Ring_{i}",  col, M, 'em_green', tx, ty, 1.2,  0.32, 0.04, segs=12)
        if i < 2:
            add_pipe_obj(f"Oxy_TubeLateral_{i}", col, M,
                         (tx, ty + 0.35, 2.2), (tx, ty - 1.65, 2.2), radius=0.04)
    make_box("Oxy_ControlPanel",  col, M, 'panel', cx + 2.0, cy + 2.8, 1.1, 1.4, 0.12, 1.0)
    make_plane("Oxy_PanelScreen", col, 'em_green', M,
               cx + 2.0, cy + 2.81, 1.4, 0.55, 1, flip_normals=False)
    scr = bpy.context.active_object
    if scr: scr.rotation_euler.x = math.pi / 2
    add_point_light("Oxy_AmbientLight", col, cx, cy, h * 0.5, energy=60, color=(0.0, 1.0, 0.3))


def add_reactor_details(col, M, cx, cy):
    h = ROOM_HEIGHT
    make_cylinder("Reactor_Base",   col, M, 'dark',      cx, cy, 0.01, 1.5, 0.06, verts=16)
    make_cylinder("Reactor_Pillar", col, M, 'wall',      cx, cy, 1.0,  0.4, 2.0,  verts=16)
    make_cylinder("Reactor_Core",   col, M, 'panel',     cx, cy, 1.5,  0.8, 1.0,  verts=16)
    make_sphere  ("Reactor_Orb",    col, M, 'em_red',    cx, cy, 2.1,  0.45)
    make_torus   ("Reactor_Ring_1", col, M, 'em_red',    cx, cy, 2.1,  0.7,  0.04, segs=24)
    make_torus   ("Reactor_Ring_2", col, M, 'em_orange', cx, cy, 2.1,  0.55, 0.03, segs=24)
    for angle in range(0, 360, 90):
        rad = math.radians(angle)
        px  = cx + 1.3 * math.cos(rad)
        py  = cy + 1.3 * math.sin(rad)
        make_cylinder(f"Reactor_PipeV_{angle}", col, M, 'pipe', px, py, h/2, 0.1, h, verts=8)
    add_point_light("Reactor_RedGlow",   col, cx, cy, 2.1, energy=150, color=(1.0, 0.1, 0.0))
    add_point_light("Reactor_FillLight", col, cx, cy, h-0.2, energy=60, color=(1.0, 0.3, 0.05))
    for i, (px, py, rz) in enumerate([
        (cx - 3.3, cy, math.pi/2),
        (cx + 3.3, cy, -math.pi/2),
    ]):
        make_box(f"Reactor_Monitor_{i}", col, M, 'panel',
                 px + math.sin(rz)*0.1, py, 1.3, 0.12, 1.5, 1.2)


def add_parts_details(col, M, cx, cy):
    h = ROOM_HEIGHT
    for i, py in enumerate([cy - 2.0, cy + 0.5]):
        make_box(f"Parts_Shelf_Back_{i}", col, M, 'dark',
                 cx - 2.5, py, 1.2, 0.12, 2.5, 2.0)
        for sh in [0.4, 0.85, 1.35, 1.8]:
            make_box(f"Parts_ShelfPlank_{i}_{int(sh*10)}", col, M, 'panel',
                     cx - 2.5, py, sh, 0.12, 2.4, 0.04)
    make_box("Parts_Workbench",      col, M, 'panel', cx+1.0, cy+2.4, 0.5, 2.5, 0.7, 0.5)
    make_box("Parts_Workbench_Leg1", col, M, 'pipe',  cx+0.1, cy+2.4, 0.25, 0.06, 0.06, 0.5)
    make_box("Parts_Workbench_Leg2", col, M, 'pipe',  cx+1.9, cy+2.4, 0.25, 0.06, 0.06, 0.5)
    add_area_light("Parts_WorkLight", col, cx+1.0, cy+2.4, h-0.3,
                   energy=100, color=(0.8, 0.85, 1.0), size=1.2)
    make_box("Parts_ToolBox", col, M, 'dark', cx+0.8, cy+2.75, 0.8, 0.4, 0.25, 0.2)
    make_torus("Parts_ToolBox_Hinge", col, M, 'pipe', cx+0.8, cy+2.75, 0.92, 0.15, 0.02, segs=8)


def add_quarters_details(col, M, cx, cy):
    h = ROOM_HEIGHT
    for i, (bx, by) in enumerate([(cx - 3.0, cy + 2.8), (cx - 3.0, cy - 2.0)]):
        make_box(f"Quarters_BunkL_{i}_Bot",  col, M, 'dark', bx, by, 0.35, 0.7, 2.0, 0.3)
        make_box(f"Quarters_BunkL_{i}_Top",  col, M, 'dark', bx, by, 1.6,  0.7, 2.0, 0.3)
        make_box(f"Quarters_BunkL_{i}_Post", col, M, 'pipe', bx+0.35, by+0.95, 1.0, 0.06, 0.06, 2.0)
        make_plane(f"Quarters_Pillow_{i}_Bot", col, 'em_blue', M, bx, by+0.7, 0.51, 0.25, 0.35)
        make_plane(f"Quarters_Pillow_{i}_Top", col, 'em_blue', M, bx, by+0.7, 1.76, 0.25, 0.35)
    make_box("Quarters_Locker_1",  col, M, 'wall',    cx+3.0, cy+2.0, 1.25, 0.5, 0.5, 2.5)
    make_box("Quarters_Locker_2",  col, M, 'wall',    cx+3.0, cy+1.4, 1.25, 0.5, 0.5, 2.5)
    make_plane("Quarters_Locker_Em", col, 'em_blue', M,
               cx+3.01, cy+1.7, 1.7, 0.04, 0.6, flip_normals=False)
    lk = bpy.context.active_object
    if lk: lk.rotation_euler.x = math.pi / 2
    make_box   ("Quarters_Screen_Frame", col, M, 'panel', cx+3.0, cy-2.5, 1.5, 0.1, 1.2, 0.8)
    make_plane ("Quarters_Screen",       col, 'em_blue', M,
                cx+3.01, cy-2.5, 1.5, 0.04, 0.35, flip_normals=False)
    scr = bpy.context.active_object
    if scr: scr.rotation_euler.x = math.pi / 2


# ============================================================
#  16. CONSTRUÇÃO COMPLETA DA NAVE
# ============================================================
def build_libertas():
    clear_scene()
    M = create_materials()

    # Hierarquia de coleções
    root      = make_col("NAVE_LIBERTAS")
    c_lounge  = make_col("01_Lounge",         root)
    c_quarto  = make_col("02_Quarto",          root)
    c_oxy     = make_col("03_Sala_Oxigenio",   root)
    c_pecas   = make_col("04_Sala_Pecas",      root)
    c_reator  = make_col("05_Sala_Reator",     root)
    c_cond    = make_col("06_Conduta_Cockpit", root)
    c_cockpit = make_col("07_Cockpit",         root)
    c_corr    = make_col("08_Corredores",      root)
    c_duct    = make_col("09_Duto_Manutencao", root)
    c_det     = make_col("10_Detalhes",        root)

    H  = ROOM_HEIGHT
    CH = CORRIDOR_HEIGHT

    # ── 1. LOUNGE ─────────────────────────────────────────────
    create_lounge(c_lounge, M)

    # ── 2. QUARTO (oeste) ─────────────────────────────────────
    create_box_room(
        "Quarto", c_quarto, M,
        cx=Q_CX, cy=0, width=8, depth=7, height=H,
        doors=[{'side': 'E', 'offset': 0.0}],
        accent='em_blue',
        light_energy=200, light_color=(0.45, 0.6, 1.0)
    )
    add_quarters_details(c_det, M, Q_CX, 0)

    # Corredor Lounge ↔ Quarto
    # x1=CORR_W_X1=-8, x2=CORR_W_X2=-4, cy=0, cw=CORR_W_W=4, cd=4.0
    corr_w_cx = (CORR_W_X1 + CORR_W_X2) / 2   # -6.0
    corr_w_cd = CORR_W_X2 - CORR_W_X1          #  4.0
    create_corridor("Corr_W", c_corr, M,
                    cx=corr_w_cx, cy=0,
                    cw=CORR_W_W, cd=corr_w_cd, h=CH,
                    accent='em_blue',
                    open_ends=['E', 'W'])   # aberto nas duas extremidades

    # ── 3. SALA DE OXIGÉNIO (este) ────────────────────────────
    create_box_room(
        "Oxigenio", c_oxy, M,
        cx=O_CX, cy=0, width=6, depth=6, height=H,
        doors=[{'side': 'W', 'offset': 0.0}],
        accent='em_green',
        light_energy=220, light_color=(0.2, 1.0, 0.4)
    )
    add_oxygen_details(c_det, M, O_CX, 0)

    # Corredor Lounge ↔ Oxigénio
    corr_e_cx = (CORR_E_X1 + CORR_E_X2) / 2   # 6.0
    corr_e_cd = CORR_E_X2 - CORR_E_X1          # 4.0
    create_corridor("Corr_E", c_corr, M,
                    cx=corr_e_cx, cy=0,
                    cw=CORR_E_W, cd=corr_e_cd, h=CH,
                    accent='em_green',
                    open_ends=['E', 'W'])

    # ── 4. SALA DE PEÇAS (sul) ────────────────────────────────
    create_box_room(
        "Pecas", c_pecas, M,
        cx=0, cy=P_CY, width=6, depth=6, height=H,
        doors=[{'side': 'N', 'offset': 0.0}, {'side': 'E', 'offset': 0.0}],
        accent='em_orange',
        light_energy=200, light_color=(1.0, 0.6, 0.2)
    )
    add_parts_details(c_det, M, 0, P_CY)

    # Corredor Lounge ↔ Peças
    corr_s_cy = (CORR_S_Y1 + CORR_S_Y2) / 2   # -5.75
    corr_s_cd = abs(CORR_S_Y2 - CORR_S_Y1)     # 3.5
    create_corridor("Corr_S", c_corr, M,
                    cx=0, cy=corr_s_cy,
                    cw=CORR_S_W, cd=corr_s_cd, h=CH,
                    accent='em_orange',
                    open_ends=['N', 'S'])

    # ── 5. SALA DO REATOR (sul-este) ──────────────────────────
    create_box_room(
        "Reator", c_reator, M,
        cx=R_CX, cy=P_CY, width=7, depth=6, height=H,
        doors=[{'side': 'W', 'offset': 0.0}],
        accent='em_red',
        light_energy=180, light_color=(1.0, 0.3, 0.1)
    )
    add_reactor_details(c_det, M, R_CX, P_CY)

    # ── 6. CONDUTA → COCKPIT (norte) ──────────────────────────
    create_conduit(c_cond, M)

    # ── 7. COCKPIT (oval, ponta norte) ────────────────────────
    create_cockpit(c_cockpit, M, cx=0, cy=COCKPIT_CY)

    # ── 8. DUTO DE MANUTENÇÃO (lateral) ───────────────────────
    create_maintenance_duct(c_duct, M)

    # ── TUBAGENS GERAIS ───────────────────────────────────────
    pipe_configs = [
        ("Pipe_Lounge_H1", (-3.8, 0, H+0.45),        ( 3.8, 0, H+0.45), 0.07),
        ("Pipe_Lounge_H2", ( 0, -3.8, H+0.45),       ( 0, 3.8, H+0.45), 0.07),
        ("Pipe_CorrW_Top", (CORR_W_X1+0.2, 0.6, CH-0.1), (CORR_W_X2-0.2, 0.6, CH-0.1), 0.05),
        ("Pipe_CorrW_Bot", (CORR_W_X1+0.2, -0.6, 0.2),   (CORR_W_X2-0.2, -0.6, 0.2),   0.04),
        ("Pipe_CorrS_L",   ( 0.6, CORR_S_Y1-0.2, CH-0.1), ( 0.6, CORR_S_Y2+0.2, CH-0.1), 0.05),
        ("Pipe_CorrE_Top", (CORR_E_X1+0.2, 0.5, CH-0.1),  (CORR_E_X2-0.2, 0.5, CH-0.1),  0.05),
        ("Pipe_Q_V1",  (Q_CX - 3.5, 3.0, 0.1),  (Q_CX - 3.5, 3.0, H - 0.1),  0.06),
        ("Pipe_Q_V2",  (Q_CX + 3.5, 3.0, 0.1),  (Q_CX + 3.5, 3.0, H - 0.1),  0.06),
        ("Pipe_Oxy_Top", (O_CX-3.0, -1.8, H-0.2), (O_CX-3.0,  2.0, H-0.2),   0.06),
        # Tubagem vertical na Conduta (teto)
        ("Pipe_Cond_L", (0 - CONDUTA_W/2 + 0.12, CONDUTA_Y1+1, H-0.15),
                        (0 - CONDUTA_W/2 + 0.12, CONDUTA_Y2-1, H-0.15), 0.05),
        ("Pipe_Cond_R", (0 + CONDUTA_W/2 - 0.12, CONDUTA_Y1+1, H-0.15),
                        (0 + CONDUTA_W/2 - 0.12, CONDUTA_Y2-1, H-0.15), 0.05),
    ]
    for pname, pstart, pend, prad in pipe_configs:
        add_pipe_obj(pname, c_det, M, pstart, pend, radius=prad)

    # ── CÂMARA DE VISÃO GERAL ─────────────────────────────────
    bpy.ops.object.camera_add(location=(0, -25, 15))
    cam = bpy.context.object
    cam.name = "Camera_Overview"
    cam.rotation_euler = (math.radians(58), 0, 0)
    bpy.context.scene.camera = cam

    # ── LUZ AMBIENTE — ESPAÇO ESCURO ──────────────────────────
    bpy.context.scene.world.use_nodes = True
    bg = bpy.context.scene.world.node_tree.nodes.get('Background')
    if bg:
        bg.inputs['Color'].default_value    = (0.005, 0.005, 0.01, 1.0)
        bg.inputs['Strength'].default_value = 0.2

    # ── RENDER ────────────────────────────────────────────────
    bpy.context.scene.render.engine = 'CYCLES'
    try:
        bpy.context.scene.cycles.samples       = 128
        bpy.context.scene.cycles.use_denoising = True
        bpy.context.scene.cycles.denoiser      = 'OPENIMAGEDENOISE'
    except Exception:
        pass

    # ── RESUMO ────────────────────────────────────────────────
    print("\n" + "=" * 64)
    print("  ESCAPE PROTOCOL — NAVE LIBERTAS  v3  |  Ambiente Gerado!")
    print("=" * 64)
    print(f"  Lounge      : centro (0,0)  r={LOUNGE_R}m  h={ROOM_HEIGHT+0.5}m")
    print(f"  Quarto      : cx={Q_CX:.1f}  8×7m  h={ROOM_HEIGHT}m")
    print(f"  Oxigénio    : cx={O_CX:.1f}  6×6m  h={ROOM_HEIGHT}m")
    print(f"  Peças       : cy={P_CY:.1f}  6×6m  h={ROOM_HEIGHT}m")
    print(f"  Reator      : cx={R_CX:.1f} cy={P_CY:.1f}  7×6m  h={ROOM_HEIGHT}m")
    print(f"  Conduta     : x=0  y=[{CONDUTA_Y1:.1f},{CONDUTA_Y2:.1f}]  cw={CONDUTA_W}m")
    print(f"  Cockpit     : cx=0 cy={COCKPIT_CY:.1f}  oval 4.5×3.5m  h=2.8m")
    print(f"  Duto        : lateral da Conduta  cw={DUCT_W}m  h=1.8m")
    print()
    print("  CORREDORES:")
    print(f"    Corr_W : x=[{CORR_W_X1:.1f},{CORR_W_X2:.1f}] — Lounge ↔ Quarto  (aberto nos 2 extremos)")
    print(f"    Corr_E : x=[{CORR_E_X1:.1f},{CORR_E_X2:.1f}] — Lounge ↔ Oxigénio (aberto nos 2 extremos)")
    print(f"    Corr_S : y=[{CORR_S_Y2:.1f},{CORR_S_Y1:.1f}] — Lounge ↔ Peças   (aberto nos 2 extremos)")
    print(f"    Conduta: y=[{CONDUTA_Y1:.1f},{CONDUTA_Y2:.1f}] — Lounge ↔ Cockpit (aberto nos 2 extremos)")
    print()
    print("  Materiais : sci-fi metálico + emissivos temáticos + vidro")
    print("  Detalhes  : tubagens, painéis, consoles, mobiliário")
    print("  Render    : Cycles 128 samples + Denoising OIDN")
    print("=" * 64 + "\n")


# ============================================================
#  PONTO DE ENTRADA
# ============================================================
build_libertas()
