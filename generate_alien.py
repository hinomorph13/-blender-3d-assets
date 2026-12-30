import bpy
import bmesh
import os

def create_advanced_alien():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

    # 1. Анатомия головы
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1)
    head = bpy.context.active_object
    head.name = "AlienHead"
    
    bm = bmesh.new()
    bm.from_mesh(head.data)
    for v in bm.verts:
        if v.co.z > 0.3: # Лоб
            v.co.x *= 1.2; v.co.y *= 1.1
        elif v.co.z < -0.5: # Подбородок
            v.co.x *= 0.5; v.co.z -= 0.3
        else: # Скулы/Надбровные
            v.co.x *= 0.8
        # Глазницы
        if abs(v.co.x) > 0.3 and abs(v.co.x) < 0.7 and v.co.z > -0.2 and v.co.z < 0.4:
            v.co.y += 0.2
    bm.to_mesh(head.data)
    bm.free()
    head.modifiers.new(name="Subdiv", type='SUBSURF').levels = 2
    bpy.ops.object.shade_smooth()

    # 2. Реалистичные глаза
    def create_eye(x_pos):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=(x_pos, -0.9, 0.15))
        eye = bpy.context.active_object
        eye.scale = (1, 0.5, 1.2); eye.rotation_euler = (0.2, 0, 0)
        
        mat = bpy.data.materials.new(name="EyeMat")
        mat.use_nodes = True
        nodes = mat.node_tree.nodes; nodes.clear()
        
        bsdf = nodes.new('ShaderNodeBsdfPrincipled')
        bsdf.inputs['Base Color'].default_value = (0.01, 0.01, 0.01, 1)
        bsdf.inputs['Roughness'].default_value = 0.03
        bsdf.inputs['Coat Weight'].default_value = 1.0
        
        out = nodes.new('ShaderNodeOutputMaterial')
        mat.node_tree.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
        eye.data.materials.append(mat)
    create_eye(0.3); create_eye(-0.3)

    # 3. Скафандр
    bpy.ops.mesh.primitive_cylinder_add(radius=0.6, depth=0.8, location=(0, 0, -1.2))
    collar = bpy.context.active_object
    collar.name = "SpacesuitCollar"
    mat_suit = bpy.data.materials.new(name="SuitMat")
    mat_suit.use_nodes = True
    nodes = mat_suit.node_tree.nodes; nodes.clear()
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = (0.2, 0.2, 0.2, 1)
    bsdf.inputs['Metallic'].default_value = 0.85
    bsdf.inputs['Roughness'].default_value = 0.25
    nodes.new('ShaderNodeOutputMaterial').inputs['Surface'].links.new(bsdf.outputs['BSDF'], nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
    collar.data.materials.append(mat_suit)

    # 4. Кожа
    skin_mat = bpy.data.materials.new(name="SkinMat")
    skin_mat.use_nodes = True
    bsdf = skin_mat.node_tree.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = (0.2, 0.3, 0.25, 1)
    skin_mat.node_tree.links.new(bsdf.outputs['BSDF'], skin_mat.node_tree.nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
    head.data.materials.append(skin_mat)

    # 5. Студийный свет
    bpy.ops.object.light_add(type='AREA', location=(2, -2, 3), rotation=(0.78, 0, 0.78))
    bpy.context.active_object.data.energy = 800 # Ключевой
    bpy.ops.object.light_add(type='AREA', location=(3, 0, 1))
    bpy.context.active_object.data.energy = 300 # Заполняющий
    bpy.ops.object.light_add(type='AREA', location=(-2, 2, 2))
    bpy.context.active_object.data.energy = 600 # Контровой
    bpy.context.active_object.data.color = (0.5, 0.7, 1)

    # Камера
    bpy.ops.object.camera_add(location=(0, -4, 0), rotation=(1.57, 0, 0))
    bpy.context.scene.camera = bpy.context.active_object

    # Рендер
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.filepath = "D:/-blender-3d-assets/renders/alien_preview.png"
    bpy.ops.render.render(write_still=True)
    
    bpy.ops.wm.save_as_mainfile(filepath="D:/-blender-3d-assets/models/alien.blend")
    bpy.ops.export_scene.gltf(filepath="D:/-blender-3d-assets/models/alien.glb")

create_advanced_alien()
