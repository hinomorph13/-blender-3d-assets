import bpy
import bmesh
import os

def create_robot_alien():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

    # 1. Анатомия головы (кубическая/механическая)
    bpy.ops.mesh.primitive_cube_add(size=1.5, location=(0, 0, 0))
    head = bpy.context.active_object
    head.name = "RobotHead"
    head.scale = (0.8, 1.2, 0.9)
    
    # Добавляем панели и детали (Bevel/Solidify)
    bpy.ops.object.modifier_add(type='BEVEL')
    head.modifiers["Bevel"].width = 0.1
    head.modifiers["Bevel"].segments = 2
    
    # Глаза (светящиеся панели)
    def create_led_eye(x_pos):
        bpy.ops.mesh.primitive_cube_add(size=0.2, location=(x_pos, -0.8, 0.2))
        eye = bpy.context.active_object
        eye.scale = (1, 0.2, 1.5)
        
        mat = bpy.data.materials.new(name="LedMat")
        mat.use_nodes = True
        nodes = mat.node_tree.nodes; nodes.clear()
        emission = nodes.new('ShaderNodeEmission')
        emission.inputs['Color'].default_value = (0.0, 1.0, 0.5, 1) # Неоновый зеленый
        emission.inputs['Strength'].default_value = 10.0
        out = nodes.new('ShaderNodeOutputMaterial')
        mat.node_tree.links.new(emission.outputs[0], out.inputs['Surface'])
        eye.data.materials.append(mat)
    create_led_eye(0.3); create_led_eye(-0.3)

    # 2. Материал металла
    metal_mat = bpy.data.materials.new(name="MetalMat")
    metal_mat.use_nodes = True
    nodes = metal_mat.node_tree.nodes; nodes.clear()
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = (0.5, 0.5, 0.5, 1)
    bsdf.inputs['Metallic'].default_value = 1.0
    bsdf.inputs['Roughness'].default_value = 0.1
    out = nodes.new('ShaderNodeOutputMaterial')
    metal_mat.node_tree.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    head.data.materials.append(metal_mat)

    # 3. Антенны/Детали
    bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=0.5, location=(0.5, 0, 1))
    
    # 4. Свет (Холодный, высококонтрастный)
    bpy.ops.object.light_add(type='AREA', location=(3, -3, 3))
    bpy.context.active_object.data.energy = 1200
    bpy.context.active_object.data.color = (0.8, 0.9, 1.0)
    
    # Камера
    bpy.ops.object.camera_add(location=(0, -4, 1), rotation=(1.3, 0, 0))
    bpy.context.scene.camera = bpy.context.active_object

    # Рендер
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.filepath = "D:/-blender-3d-assets/renders/alien_preview.png"
    bpy.ops.render.render(write_still=True)
    
    bpy.ops.wm.save_as_mainfile(filepath="D:/-blender-3d-assets/models/alien.blend")
    bpy.ops.export_scene.gltf(filepath="D:/-blender-3d-assets/models/alien.glb")

create_robot_alien()
