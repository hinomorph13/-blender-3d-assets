import bpy
import bmesh
import os

def create_advanced_alien():
    # 1. Очистка
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

    # 2. Анатомия головы
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1)
    head = bpy.context.active_object
    head.name = "AlienHead"
    
    # Деформация через bmesh
    me = head.data
    bm = bmesh.new()
    bm.from_mesh(me)
    
    # Расширение лба, сужение скул, заострение подбородка
    for v in bm.verts:
        if v.co.z > 0.3: # Лоб
            v.co.x *= 1.2
            v.co.y *= 1.1
        elif v.co.z < -0.5: # Подбородок
            v.co.x *= 0.5
            v.co.z -= 0.3
        else: # Скулы
            v.co.x *= 0.8
            
    # Глазницы
    for v in bm.verts:
        if abs(v.co.x) > 0.3 and abs(v.co.x) < 0.7 and v.co.z > -0.2 and v.co.z < 0.4:
            v.co.y += 0.2
            
    bm.to_mesh(me)
    bm.free()
    
    subsurf = head.modifiers.new(name="Subdiv", type='SUBSURF')
    subsurf.levels = 2
    bpy.ops.object.shade_smooth()

    # 3. Глаза (неоново-синий ободок)
    def create_eye(x_pos):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=(x_pos, -0.9, 0.15))
        eye = bpy.context.active_object
        eye.scale = (1, 0.5, 1.2)
        eye.rotation_euler = (0.2, 0, 0)
        
        mat = bpy.data.materials.new(name="EyeMat")
        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        nodes.clear()
        
        # Shader: Glossy + Emission rim
        out = nodes.new('ShaderNodeOutputMaterial')
        mix = nodes.new('ShaderNodeMixShader')
        glossy = nodes.new('ShaderNodeBsdfGlossy')
        glossy.inputs['Roughness'].default_value = 0.05
        emission = nodes.new('ShaderNodeEmission')
        emission.inputs['Color'].default_value = (0.0, 0.5, 1.0, 1)
        emission.inputs['Strength'].default_value = 2.0
        
        links = mat.node_tree.links
        links.new(glossy.outputs[0], mix.inputs[1])
        links.new(emission.outputs[0], mix.inputs[2])
        links.new(mix.outputs[0], out.inputs[0])
        
        eye.data.materials.append(mat)
    
    create_eye(0.3)
    create_eye(-0.3)

    # 4. Скафандр (рельефный воротник)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.5, depth=0.8, location=(0, 0, -1.2))
    collar = bpy.context.active_object
    collar.name = "SpacesuitCollar"

    # 5. Кожа с процедурным рельефом
    skin_mat = bpy.data.materials.new(name="SkinMat")
    skin_mat.use_nodes = True
    nodes = skin_mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    noise = nodes.new('ShaderNodeTexNoise')
    bump = nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.2
    
    nodes.links.new(noise.outputs['Fac'], bump.inputs['Height'])
    nodes.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    bsdf.inputs['Base Color'].default_value = (0.2, 0.3, 0.25, 1)
    
    head.data.materials.append(skin_mat)

    # 6. Свет и Камера
    bpy.ops.object.light_add(type='AREA', location=(2, -2, 3)) # Ключевой
    bpy.ops.object.light_add(type='AREA', location=(-3, 2, 2)) # Контровой (контрастный)
    bpy.context.active_object.data.energy = 800
    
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
