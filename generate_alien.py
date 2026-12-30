import bpy
import bmesh
import os

def create_alien_xenomorph():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

    # 1. Анатомия головы (вытянутая, характерная для ксеноморфа)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1)
    head = bpy.context.active_object
    head.name = "AlienHead"
    
    bm = bmesh.new()
    bm.from_mesh(head.data)
    for v in bm.verts:
        # Вытяжение задней части головы
        if v.co.y < -0.2:
            v.co.y *= 2.5
            v.co.z += 0.5
        # Заострение морды
        if v.co.y > 0.5:
            v.co.x *= 0.6
            v.co.z *= 0.8
    bm.to_mesh(head.data)
    bm.free()
    
    head.scale = (0.7, 1.5, 0.8)
    head.modifiers.new(name="Subdiv", type='SUBSURF').levels = 2
    bpy.ops.object.shade_smooth()

    # 2. Материал (Черный, блестящий, "органический")
    skin_mat = bpy.data.materials.new(name="XenoSkin")
    skin_mat.use_nodes = True
    nodes = skin_mat.node_tree.nodes; nodes.clear()
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = (0.02, 0.02, 0.03, 1)
    bsdf.inputs['Roughness'].default_value = 0.1
    bsdf.inputs['Metallic'].default_value = 0.5
    bsdf.inputs['Specular IOR Level'].default_value = 0.8
    out = nodes.new('ShaderNodeOutputMaterial')
    skin_mat.node_tree.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    head.data.materials.append(skin_mat)

    # 3. Челюсти (дополнительный меш)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.2, depth=0.6, location=(0, 0.8, -0.3))
    jaw = bpy.context.active_object
    jaw.rotation_euler = (1.57, 0, 0)
    jaw.data.materials.append(skin_mat)

    # 4. Свет (Драматичный, высокий контраст)
    bpy.ops.object.light_add(type='AREA', location=(2, -2, 4), rotation=(0.5, 0, 0.5))
    bpy.context.active_object.data.energy = 1000
    bpy.context.active_object.data.color = (0.9, 0.9, 1.0)
    
    bpy.ops.object.light_add(type='POINT', location=(0, 2, 1))
    bpy.context.active_object.data.energy = 500
    bpy.context.active_object.data.color = (0.2, 0.5, 0.8) # Синеватый контровой

    # Камера
    bpy.ops.object.camera_add(location=(0, -5, 1), rotation=(1.4, 0, 0))
    bpy.context.scene.camera = bpy.context.active_object

    # Рендер
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.filepath = "D:/-blender-3d-assets/renders/alien_preview.png"
    bpy.ops.render.render(write_still=True)
    
    bpy.ops.wm.save_as_mainfile(filepath="D:/-blender-3d-assets/models/alien.blend")
    bpy.ops.export_scene.gltf(filepath="D:/-blender-3d-assets/models/alien.glb")

create_alien_xenomorph()
