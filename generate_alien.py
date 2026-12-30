import bpy
import bmesh
import os

def create_cyberpunk_xenomorph():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

    # 1. Биомеханическая голова
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1)
    head = bpy.context.active_object
    head.scale = (0.6, 1.4, 0.7)
    
    bm = bmesh.new()
    bm.from_mesh(head.data)
    for v in bm.verts:
        if v.co.y < -0.2: v.co.y *= 1.8
        v.co.z += (v.co.x**2) * 0.3
    bm.to_mesh(head.data)
    bm.free()
    
    # 2. Кибер-импланты
    bpy.ops.mesh.primitive_cylinder_add(radius=0.1, depth=0.4, location=(0.3, 0.2, 0.4))
    cable = bpy.context.active_object
    cable.rotation_euler = (0.5, 0, 0)
    
    # 3. Материалы
    skin_mat = bpy.data.materials.new(name="BioSkin")
    skin_mat.use_nodes = True
    nodes = skin_mat.node_tree.nodes; nodes.clear()
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = (0.05, 0.05, 0.08, 1)
    bsdf.inputs['Roughness'].default_value = 0.2
    out = nodes.new('ShaderNodeOutputMaterial')
    skin_mat.node_tree.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    head.data.materials.append(skin_mat)
    
    chrome_mat = bpy.data.materials.new(name="Chrome")
    chrome_mat.use_nodes = True
    nodes = chrome_mat.node_tree.nodes; nodes.clear()
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Metallic'].default_value = 1.0
    bsdf.inputs['Roughness'].default_value = 0.05
    out = nodes.new('ShaderNodeOutputMaterial')
    chrome_mat.node_tree.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    cable.data.materials.append(chrome_mat)

    # 4. Свет и камера
    bpy.ops.object.light_add(type='POINT', location=(0.5, 0.5, 0.5))
    bpy.context.active_object.data.color = (1.0, 0.0, 0.5)
    bpy.context.active_object.data.energy = 300

    bpy.ops.object.camera_add(location=(0, -4, 1), rotation=(1.4, 0, 0))
    bpy.context.scene.camera = bpy.context.active_object

    # Рендер
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.filepath = "D:/-blender-3d-assets/renders/alien_preview.png"
    bpy.ops.render.render(write_still=True)
    
    bpy.ops.wm.save_as_mainfile(filepath="D:/-blender-3d-assets/models/alien.blend")
    bpy.ops.export_scene.gltf(filepath="D:/-blender-3d-assets/models/alien.glb")

create_cyberpunk_xenomorph()
