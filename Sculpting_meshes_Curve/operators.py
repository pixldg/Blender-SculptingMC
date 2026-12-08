import bpy
import bmesh
import math

# ============================================================
# ADD MESH
# ============================================================
def mesh_from_bmesh(name, bm):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return mesh


# ------------------------------------------------------------
# PLANE
# ------------------------------------------------------------

def build_plane(radius=1.0):
    bm = bmesh.new()

    bmesh.ops.create_grid(
        bm,
        x_segments=2,
        y_segments=2,
        size=radius
    )

    return mesh_from_bmesh("Plane", bm)


# ------------------------------------------------------------
# UV SPHERE
# ------------------------------------------------------------

def build_uv_sphere(radius=1.0, segments=32, rings=16):
    bm = bmesh.new()

    bmesh.ops.create_uvsphere(
        bm,
        u_segments=segments,
        v_segments=rings,
        radius=radius
    )

    return mesh_from_bmesh("UV Sphere", bm)


# ------------------------------------------------------------
# ICOSPHERE
# ------------------------------------------------------------

def build_ico_sphere(radius=1.0, subdivisions=2):
    bm = bmesh.new()

    bmesh.ops.create_icosphere(
        bm,
        subdivisions=subdivisions,
        radius=radius
    )

    return mesh_from_bmesh("Icosphere", bm)


# ------------------------------------------------------------
# QUAD SPHERE
# ------------------------------------------------------------

def build_quad_sphere(radius=1.0, subdivisions=2):
    bm = bmesh.new()

    bmesh.ops.create_cube(
        bm,
        size=2.0 * radius
    )

    cuts = (2 ** subdivisions) - 1

    bmesh.ops.subdivide_edges(
        bm,
        edges=list(bm.edges),
        cuts=cuts,
        use_grid_fill=True
    )

    for vert in bm.verts:
        if vert.co.length > 0:
            vert.co.normalize()
            vert.co *= radius

    bmesh.ops.recalc_face_normals(
        bm,
        faces=list(bm.faces)
    )

    return mesh_from_bmesh("Quad Sphere", bm)


# ------------------------------------------------------------
# CUBE
# ------------------------------------------------------------

def build_cube(size_x=2.0, size_y=2.0, size_z=2.0,
               roundness=0.0, segments=4):

    bm = bmesh.new()

    bmesh.ops.create_cube(
        bm,
        size=1.0
    )

    for vert in bm.verts:
        vert.co.x *= size_x
        vert.co.y *= size_y
        vert.co.z *= size_z

    if roundness > 0.0:
        bevel_width = min(
            roundness,
            min(size_x, size_y, size_z) * 0.49
        )

        bmesh.ops.bevel(
            bm,
            geom=list(bm.verts) + list(bm.edges),
            offset=bevel_width,
            segments=max(1, segments),
            profile=0.5,
            affect='EDGES',
            clamp_overlap=True,
        )

    return mesh_from_bmesh("Cube", bm)


# ------------------------------------------------------------
# CYLINDER
# ------------------------------------------------------------

def build_cylinder(
    radius=1.0,
    segments=32,
    depth=2.0,
    hollow=False,
    inner_radius=0.6
):
    if not hollow:
        bm = bmesh.new()

        bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            cap_tris=False,
            segments=segments,
            radius1=radius,
            radius2=radius,
            depth=depth
        )

        return mesh_from_bmesh("Cylinder", bm)

    inner_radius = min(inner_radius, radius - 0.001)
    inner_radius = max(0.001, inner_radius)

    half_depth = depth / 2.0

    verts = []
    faces = []

    # Ring order:
    # 0 = outer bottom
    # 1 = outer top
    # 2 = inner bottom
    # 3 = inner top

    for ring_radius, z in (
        (radius, -half_depth),
        (radius, half_depth),
        (inner_radius, -half_depth),
        (inner_radius, half_depth),
    ):
        for i in range(segments):
            angle = 2.0 * math.pi * i / segments
            verts.append((
                ring_radius * math.cos(angle),
                ring_radius * math.sin(angle),
                z
            ))

    outer_bottom = 0
    outer_top = segments
    inner_bottom = segments * 2
    inner_top = segments * 3

    for i in range(segments):
        j = (i + 1) % segments

        ob_i = outer_bottom + i
        ob_j = outer_bottom + j
        ot_i = outer_top + i
        ot_j = outer_top + j

        ib_i = inner_bottom + i
        ib_j = inner_bottom + j
        it_i = inner_top + i
        it_j = inner_top + j

        faces.append((ob_i, ob_j, ot_j, ot_i))
        faces.append((ib_i, it_i, it_j, ib_j))
        faces.append((ot_i, ot_j, it_j, it_i))
        faces.append((ob_j, ob_i, ib_i, ib_j))

    mesh = bpy.data.meshes.new("Cylinder")
    mesh.from_pydata(verts, [], faces)
    mesh.update()

    bm = bmesh.new()
    bm.from_mesh(mesh)

    bmesh.ops.recalc_face_normals(
        bm,
        faces=list(bm.faces)
    )

    bm.to_mesh(mesh)
    bm.free()
    mesh.update()

    return mesh


# ------------------------------------------------------------
# CONE
# ------------------------------------------------------------

def build_cone(
    radius=1.0,
    top_radius=0.0,
    segments=32,
    depth=2.0
):
    bm = bmesh.new()

    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=radius,
        radius2=top_radius,
        depth=depth
    )

    return mesh_from_bmesh("Cone", bm)


# ------------------------------------------------------------
# TORUS
# ------------------------------------------------------------

def build_torus(
    radius=1.0,
    minor_radius=0.25,
    segments=48,
    minor_segments=12
):
    verts = []
    faces = []

    for i in range(segments):
        u = 2.0 * math.pi * i / segments
        cos_u = math.cos(u)
        sin_u = math.sin(u)

        for j in range(minor_segments):
            v = 2.0 * math.pi * j / minor_segments

            ring_radius = radius + minor_radius * math.cos(v)

            x = ring_radius * cos_u
            y = ring_radius * sin_u
            z = minor_radius * math.sin(v)

            verts.append((x, y, z))

    for i in range(segments):
        for j in range(minor_segments):
            a = i * minor_segments + j
            b = i * minor_segments + (j + 1) % minor_segments
            c = ((i + 1) % segments) * minor_segments + (
                (j + 1) % minor_segments
            )
            d = ((i + 1) % segments) * minor_segments + j

            faces.append((a, b, c, d))

    mesh = bpy.data.meshes.new("Torus")
    mesh.from_pydata(verts, [], faces)
    mesh.update()

    bm = bmesh.new()
    bm.from_mesh(mesh)

    bmesh.ops.recalc_face_normals(
        bm,
        faces=list(bm.faces)
    )

    bm.to_mesh(mesh)
    bm.free()
    mesh.update()

    return mesh


# ------------------------------------------------------------
# CAPSULE
# ------------------------------------------------------------

def build_capsule(radius=1.0, segments=32, rings=8):
    verts = []
    faces = []
    profile = []

    for i in range(rings + 1):
        angle = -math.pi / 2.0 + (
            (math.pi / 2.0) * i / rings
        )

        r = radius * math.cos(angle)
        z = -radius + radius * math.sin(angle)

        profile.append((r, z))

    for i in range(rings + 1):
        angle = (math.pi / 2.0) * i / rings

        r = radius * math.cos(angle)
        z = radius + radius * math.sin(angle)

        profile.append((r, z))

    for r, z in profile:
        for i in range(segments):
            angle = 2.0 * math.pi * i / segments
            verts.append((
                r * math.cos(angle),
                r * math.sin(angle),
                z
            ))

    profile_count = len(profile)

    for ring in range(profile_count - 1):
        for i in range(segments):
            j = (i + 1) % segments

            a = ring * segments + i
            b = ring * segments + j
            c = (ring + 1) * segments + j
            d = (ring + 1) * segments + i

            faces.append((a, b, c, d))

    bottom_pole = len(verts)
    verts.append((0.0, 0.0, -2.0 * radius))

    top_pole = len(verts)
    verts.append((0.0, 0.0, 2.0 * radius))

    first_ring = 0
    last_ring = profile_count - 1

    for i in range(segments):
        j = (i + 1) % segments

        faces.append((
            bottom_pole,
            first_ring * segments + j,
            first_ring * segments + i
        ))

        faces.append((
            last_ring * segments + i,
            last_ring * segments + j,
            top_pole
        ))

    mesh = bpy.data.meshes.new("Capsule")
    mesh.from_pydata(verts, [], faces)
    mesh.update()

    bm = bmesh.new()
    bm.from_mesh(mesh)

    bmesh.ops.recalc_face_normals(
        bm,
        faces=list(bm.faces)
    )

    bm.to_mesh(mesh)
    bm.free()
    mesh.update()

    return mesh


# ------------------------------------------------------------
# BUILD SELECTED MESH
# ------------------------------------------------------------

def build_selected_mesh(operator):
    mesh_type = operator.mesh_type

    if mesh_type == 'PLANE':
        return build_plane(
            radius=operator.radius
        )

    elif mesh_type == 'SPHERE':
        return build_uv_sphere(
            radius=operator.radius,
            segments=operator.segments,
            rings=operator.rings
        )

    elif mesh_type == 'ICO':
        return build_ico_sphere(
            radius=operator.radius,
            subdivisions=operator.subdivisions
        )

    elif mesh_type == 'QUADSPHERE':
        return build_quad_sphere(
            radius=operator.radius,
            subdivisions=operator.subdivisions
        )

    elif mesh_type == 'CUBE':
        return build_cube(
            size_x=operator.size_x,
            size_y=operator.size_y,
            size_z=operator.size_z,
            roundness=operator.roundness,
            segments=operator.round_segments
        )

    elif mesh_type == 'CYLINDER':
        return build_cylinder(
            radius=operator.radius,
            segments=operator.segments,
            depth=operator.depth,
            hollow=operator.hollow,
            inner_radius=operator.inner_radius
        )

    elif mesh_type == 'CONE':
        return build_cone(
            radius=operator.radius,
            top_radius=operator.top_radius,
            segments=operator.segments,
            depth=operator.depth
        )

    elif mesh_type == 'TORUS':
        return build_torus(
            radius=operator.radius,
            minor_radius=operator.minor_radius,
            segments=operator.segments,
            minor_segments=operator.minor_segments
        )

    elif mesh_type == 'CAPSULE':
        return build_capsule(
            radius=operator.radius,
            segments=operator.segments,
            rings=operator.rings
        )

    return None


# ------------------------------------------------------------
# UPDATE PRIMITIVE
# ------------------------------------------------------------

def update_primitive(self, context):
    if context is None:
        return

    if not getattr(self, "object_name", ""):
        return

    obj = bpy.data.objects.get(self.object_name)

    if obj is None or obj.type != 'MESH':
        return

    new_mesh = build_selected_mesh(self)

    if new_mesh is None:
        return

    old_mesh = obj.data
    obj.data = new_mesh

    if old_mesh.users == 0:
        bpy.data.meshes.remove(old_mesh)


def select_active_object(context, obj):
    if context.object and context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')

    bpy.ops.object.select_all(action='DESELECT')

    obj.select_set(True)
    context.view_layer.objects.active = obj


# ------------------------------------------------------------
# ADD MESH OPERATOR
# ------------------------------------------------------------

def get_primitive_name(mesh_type):
    names = {
        'PLANE': "Plane",
        'SPHERE': "UV Sphere",
        'ICO': "Icosphere",
        'QUADSPHERE': "Quad Sphere",
        'CUBE': "Cube",
        'CYLINDER': "Cylinder",
        'CONE': "Cone",
        'TORUS': "Torus",
        'CAPSULE': "Capsule",
    }

    return names.get(mesh_type, "Sculpt Primitive")


class SCULPT_OT_add_mesh_object(bpy.types.Operator):
    bl_idname = "sculpt.add_mesh_object"
    bl_label = "Add Mesh"
    bl_description = "Add a primitive mesh and enter Sculpt Mode"
    bl_options = {'REGISTER', 'UNDO'}

    mesh_type: bpy.props.EnumProperty(
        name="Primitive",
        items=[
            ('PLANE', "Plane", "Add a plane"),
            ('SPHERE', "UV Sphere", "Add a UV sphere"),
            ('ICO', "Icosphere", "Add an icosphere"),
            ('QUADSPHERE', "Quad Sphere", "Add a quad sphere"),
            ('CUBE', "Cube", "Add a cube with optional rounded edges"),
            ('CYLINDER', "Cylinder", "Add a solid or hollow cylinder"),
            ('CONE', "Cone", "Add a cone or frustum"),
            ('TORUS', "Torus", "Add a torus"),
            ('CAPSULE', "Capsule", "Add a capsule"),
        ],
        default='CUBE'
    )

    radius: bpy.props.FloatProperty(
        name="Radius",
        description="Base radius or half-size",
        default=1.0,
        min=0.01,
        max=1000.0,
        update=update_primitive
    )

    # Independent cube dimensions
    size_x: bpy.props.FloatProperty(
        name="Size X",
        description="Width along the X axis",
        default=2.0,
        min=0.01,
        max=2000.0,
        update=update_primitive
    )

    size_y: bpy.props.FloatProperty(
        name="Size Y",
        description="Depth along the Y axis",
        default=2.0,
        min=0.01,
        max=2000.0,
        update=update_primitive
    )

    size_z: bpy.props.FloatProperty(
        name="Size Z",
        description="Height along the Z axis",
        default=2.0,
        min=0.01,
        max=2000.0,
        update=update_primitive
    )

    segments: bpy.props.IntProperty(
        name="Segments",
        description="Radial segment count",
        default=32,
        min=3,
        max=128,
        update=update_primitive
    )

    rings: bpy.props.IntProperty(
        name="Rings",
        description="Vertical ring count",
        default=16,
        min=2,
        max=128,
        update=update_primitive
    )

    subdivisions: bpy.props.IntProperty(
        name="Subdivisions",
        description="Subdivision level",
        default=2,
        min=1,
        max=6,
        update=update_primitive
    )

    depth: bpy.props.FloatProperty(
        name="Depth",
        description="Height or depth of the primitive",
        default=2.0,
        min=0.01,
        max=2000.0,
        update=update_primitive
    )

    top_radius: bpy.props.FloatProperty(
        name="Top Radius",
        description="Radius at the top of the cone or frustum",
        default=0.0,
        min=0.0,
        max=1000.0,
        update=update_primitive
    )

    minor_radius: bpy.props.FloatProperty(
        name="Minor Radius",
        description="Thickness of the torus tube",
        default=0.25,
        min=0.01,
        max=100.0,
        update=update_primitive
    )

    minor_segments: bpy.props.IntProperty(
        name="Minor Segments",
        description="Segments around the torus tube",
        default=12,
        min=3,
        max=128,
        update=update_primitive
    )

    hollow: bpy.props.BoolProperty(
        name="Hollow",
        description="Create a tube open at both ends",
        default=False,
        update=update_primitive
    )

    inner_radius: bpy.props.FloatProperty(
        name="Inner Radius",
        description="Radius of the inner wall",
        default=0.6,
        min=0.001,
        max=999.0,
        update=update_primitive
    )

    roundness: bpy.props.FloatProperty(
        name="Roundness",
        description="Amount of rounding applied to cube edges",
        default=0.0,
        min=0.0,
        max=999.0,
        update=update_primitive
    )

    round_segments: bpy.props.IntProperty(
        name="Round Segments",
        description="Number of segments along rounded edges",
        default=4,
        min=1,
        max=16,
        update=update_primitive
    )

    object_name: bpy.props.StringProperty(
        options={'HIDDEN'}
    )

    previous_object_name: bpy.props.StringProperty(
        options={'HIDDEN'}
    )

    # --------------------------------------------------------
    # DRAW
    # --------------------------------------------------------

    def draw(self, context):
        layout = self.layout

        layout.label(text="Primitive Settings")

        if self.mesh_type == 'PLANE':
            layout.prop(self, "radius", text="Size")

        elif self.mesh_type == 'SPHERE':
            layout.prop(self, "radius")
            layout.prop(self, "segments")
            layout.prop(self, "rings")

        elif self.mesh_type == 'ICO':
            layout.prop(self, "radius")
            layout.prop(self, "subdivisions")

        elif self.mesh_type == 'QUADSPHERE':
            layout.prop(self, "radius")
            layout.prop(self, "subdivisions")

        elif self.mesh_type == 'CUBE':
            layout.prop(self, "size_x")
            layout.prop(self, "size_y")
            layout.prop(self, "size_z")
            layout.prop(self, "roundness")

            if self.roundness > 0.0:
                layout.prop(self, "round_segments")

        elif self.mesh_type == 'CYLINDER':
            layout.prop(self, "radius", text="Outer Radius")
            layout.prop(self, "depth")
            layout.prop(self, "segments")
            layout.prop(self, "hollow")

            if self.hollow:
                layout.prop(self, "inner_radius")

                if self.inner_radius >= self.radius:
                    layout.label(
                        text="Inner radius must be smaller",
                        icon='ERROR'
                    )

        elif self.mesh_type == 'CONE':
            layout.prop(self, "radius", text="Bottom Radius")
            layout.prop(self, "top_radius")
            layout.prop(self, "depth")
            layout.prop(self, "segments")

        elif self.mesh_type == 'TORUS':
            layout.prop(self, "radius")
            layout.prop(self, "minor_radius")
            layout.prop(self, "segments")
            layout.prop(self, "minor_segments")

        elif self.mesh_type == 'CAPSULE':
            layout.prop(self, "radius")
            layout.prop(self, "segments")
            layout.prop(self, "rings")

        layout.separator()
        layout.label(
            text="Object Parameters",
            icon='INFO'
        )

    # --------------------------------------------------------
    # INVOKE
    # --------------------------------------------------------

    def invoke(self, context, event):
        previous = context.view_layer.objects.active

        self.previous_object_name = (
            previous.name
            if previous and previous.type == 'MESH'
            else ""
        )

        if context.object and context.object.mode != 'OBJECT':
            bpy.ops.object.mode_set(mode='OBJECT')

        mesh = build_selected_mesh(self)

        if mesh is None:
            self.report({'ERROR'}, "Could not create mesh")
            return {'CANCELLED'}

        primitive_name = get_primitive_name(self.mesh_type)
        obj = bpy.data.objects.new(primitive_name, mesh)
        context.collection.objects.link(obj)

        self.object_name = obj.name

        select_active_object(context, obj)

        return context.window_manager.invoke_props_dialog(
            self,
            width=340
        )

    # --------------------------------------------------------
    # EXECUTE
    # --------------------------------------------------------

    def execute(self, context):
        obj = bpy.data.objects.get(self.object_name)

        if obj is None:
            mesh = build_selected_mesh(self)

            if mesh is None:
                self.report({'ERROR'}, "Could not create mesh")
                return {'CANCELLED'}

            primitive_name = get_primitive_name(self.mesh_type)
            obj = bpy.data.objects.new(primitive_name, mesh)
            context.collection.objects.link(obj)
            self.object_name = obj.name

        else:
            new_mesh = build_selected_mesh(self)

            if new_mesh is None:
                self.report({'ERROR'}, "Could not create mesh")
                return {'CANCELLED'}

            old_mesh = obj.data
            obj.data = new_mesh

            if old_mesh.users == 0:
                bpy.data.meshes.remove(old_mesh)

        select_active_object(context, obj)

        bpy.ops.object.mode_set(mode='SCULPT')

        return {'FINISHED'}

    # --------------------------------------------------------
    # CANCEL
    # --------------------------------------------------------

    def cancel(self, context):
        obj = bpy.data.objects.get(self.object_name)

        if obj is not None:
            mesh = obj.data
            bpy.data.objects.remove(obj, do_unlink=True)

            if mesh and mesh.users == 0:
                bpy.data.meshes.remove(mesh)

        previous = bpy.data.objects.get(self.previous_object_name)

        if previous and previous.type == 'MESH':
            select_active_object(context, previous)
            bpy.ops.object.mode_set(mode='SCULPT')
                        
# ============================================================
# CLONE
# ============================================================

class SCULPT_OT_clone_object(bpy.types.Operator):
    bl_idname = "sculpt.clone_object"
    bl_label = "Clone"
    bl_description = "Duplicates the active mesh with an optional mirror"
    bl_options = {'UNDO'}

    mirror_clone: bpy.props.BoolProperty(
        name="Mirror the clone",
        description="Mirror the cloned object",
        default=True
    )
    axis: bpy.props.EnumProperty(
        name="Mirror Axis",
        description="Axis on which to mirror the clone",
        items=[
            ('X', "X", "Mirror on X axis"),
            ('Y', "Y", "Mirror on Y axis"),
            ('Z', "Z", "Mirror on Z axis"),
        ],
        default='X'
    )

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        return (
            context.mode == 'SCULPT'
            and obj
            and obj.type == 'MESH'
        )

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        layout = self.layout

        layout.prop(self, "mirror_clone")

        row = layout.row(align=True)
        row.enabled = self.mirror_clone
        row.prop(self, "axis", expand=True)

    def execute(self, context):

        original = context.active_object
        original_location = original.location.copy()

        
        bpy.ops.object.mode_set(mode='OBJECT')

        
        bpy.ops.object.duplicate()

        clone = context.active_object
        
        bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')

        
        if self.mirror_clone:

            for vertex in clone.data.vertices:

                if self.axis == 'X':
                    vertex.co.x *= -1

                elif self.axis == 'Y':
                    vertex.co.y *= -1

                elif self.axis == 'Z':
                    vertex.co.z *= -1        

        
        clone.location = original_location.copy()

        if self.mirror_clone:

            if self.axis == 'X':
                clone.location.x = -original_location.x

            elif self.axis == 'Y':
                clone.location.y = -original_location.y

            elif self.axis == 'Z':
                clone.location.z = -original_location.z
       
        clone.scale = (1.0, 1.0, 1.0)

        
        bpy.ops.object.mode_set(mode='SCULPT')

        return {'FINISHED'}

# ============================================================
# BACK TO SCULPT
# ============================================================

class SCULPT_OT_back_to_sculpt(bpy.types.Operator):
    bl_idname = "sculpt.back_to_sculpt"
    bl_label = "Sculpt on Mesh"
    bl_description = "Returns to Sculpt Mode"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        return obj and obj.type == 'MESH' and context.mode != 'SCULPT'

    def execute(self, context):
        bpy.ops.object.mode_set(mode='SCULPT')
        return {'FINISHED'}


# ============================================================
# JOIN
# ============================================================

class SCULPT_OT_join_meshes(bpy.types.Operator):
    bl_idname = "sculpt.join_meshes"
    bl_label = "Join"
    bl_description = "Joins selected meshes"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'SCULPT' and len(context.selected_objects) > 1

    def execute(self, context):
        bpy.ops.object.mode_set(mode='OBJECT')
        bpy.ops.object.join()
        bpy.ops.object.mode_set(mode='SCULPT')
        return {'FINISHED'}


# ============================================================
# BOOLEAN
# ============================================================

class SCULPT_OT_boolean_modifier(bpy.types.Operator):
    bl_idname = "sculpt.add_boolean_modifier"
    bl_label = "Boolean Difference"
    bl_description = "Adds a boolean DIFFERENCE modifier and hides the cutter"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'SCULPT' and len(context.selected_objects) > 1

    def execute(self, context):
        bpy.ops.object.mode_set(mode='OBJECT')

        active = context.active_object
        target = next(o for o in context.selected_objects if o != active)

        mod = active.modifiers.new("Boolean", 'BOOLEAN')
        mod.operation = 'DIFFERENCE'
        mod.object = target

        target.hide_set(True)
        target.hide_render = True

        bpy.ops.object.mode_set(mode='SCULPT')
        return {'FINISHED'}


# ============================================================
# MULTIRESOLUTION
# ============================================================

class SCULPT_OT_add_multires(bpy.types.Operator):
    bl_idname = "sculpt.add_multires"
    bl_label = "Add Multires (Sculpt Base Mesh)"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        return obj and obj.type == 'MESH'

    def execute(self, context):
        obj = context.active_object

        if context.mode != 'OBJECT':
            bpy.ops.object.mode_set(mode='OBJECT')

        mod = obj.modifiers.new(name="Multires", type='MULTIRES')
        mod.use_sculpt_base_mesh = True

        bpy.ops.object.mode_set(mode='SCULPT')

        return {'FINISHED'}


# ============================================================
# MIRROR
# ============================================================

class SCULPT_OT_add_mirror(bpy.types.Operator):
    bl_idname = "sculpt.add_mirror"
    bl_label = "Mirror"
    bl_description = "Adds a mirror"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'SCULPT' and context.active_object is not None

    def execute(self, context):
        obj = context.active_object
        if not any(m.type == 'MIRROR' for m in obj.modifiers):
            mod = obj.modifiers.new("Mirror", 'MIRROR')
            mod.use_clip = True
            mod.use_mirror_merge = True
        return {'FINISHED'}


class SCULPT_OT_apply_mirror(bpy.types.Operator):
    bl_idname = "sculpt.apply_mirror"
    bl_label = "Apply Mirror"
    bl_description = "Applies the mirror modifier"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        return context.mode == 'SCULPT' and obj and any(m.type == 'MIRROR' for m in obj.modifiers)

    def execute(self, context):
        obj = context.active_object
        mirror_mod = next(m for m in obj.modifiers if m.type == 'MIRROR')

        bpy.ops.object.mode_set(mode='OBJECT')
        bpy.ops.object.modifier_apply(modifier=mirror_mod.name)
        bpy.ops.object.mode_set(mode='SCULPT')
        return {'FINISHED'}


# ============================================================
# CURVE
# ============================================================

class SCULPT_OT_add_curve(bpy.types.Operator):
    bl_idname = "sculpt.add_curve"
    bl_label = "Curve"
    bl_description = "Adds a Bezier curve for sculpting"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'SCULPT'

    def execute(self, context):
        bpy.ops.object.mode_set(mode='OBJECT')
        bpy.ops.curve.primitive_bezier_curve_add()
        curve = context.active_object.data
        curve.dimensions = '3D'
        curve.bevel_resolution = 4
        bpy.ops.object.mode_set(mode='EDIT')
        return {'FINISHED'}

class SCULPT_OT_finish_curve(bpy.types.Operator):
    bl_idname = "sculpt.finish_curve"
    bl_label = "Sculpt on Curve"
    bl_description = "Evaluates curve geometry, converts to mesh, enters Sculpt Mode"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.active_object and context.active_object.type == 'CURVE'

    def execute(self, context):
        obj = context.active_object
        curve = obj.data

        bevel = curve.bevel_depth
        extrude = curve.extrude

        if bevel == 0 and extrude == 0:
            curve.bevel_depth = 0.04
            curve.use_fill_caps = True
        elif bevel > 0:
            curve.use_fill_caps = True

        bpy.ops.object.mode_set(mode='OBJECT')
        bpy.ops.object.convert(target='MESH')
        bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
        bpy.ops.object.shade_flat()
        bpy.ops.object.mode_set(mode='SCULPT')
        return {'FINISHED'}


# ============================================================
# REGISTER
# ============================================================

classes = (
    SCULPT_OT_add_mesh_object,
    SCULPT_OT_clone_object,
    SCULPT_OT_back_to_sculpt,
    SCULPT_OT_join_meshes,
    SCULPT_OT_boolean_modifier,
    SCULPT_OT_add_multires,
    SCULPT_OT_add_mirror,
    SCULPT_OT_apply_mirror,
    SCULPT_OT_add_curve,
    SCULPT_OT_finish_curve,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
