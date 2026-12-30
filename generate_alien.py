import bpy
import os

def create_alien():
    # 1. Очистка
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

    # 2. Создание головы (Грушевидная форма на основе UV-сферы)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 0, 0))
    head = bpy.context.active_object
    head.name = "AlienHead"
    
    # Модификация формы
    head.scale = (0.8, 1, 1.2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    
    # Subdivision
    subsurf = head.modifiers.new(name="Subdiv", type='SUBSURF')
    subsurf.levels = 2
    subsurf.render_levels = 2
    bpy.ops.object.shade_smooth()

    # Шея (Простой цилиндр, присоединенный или сгруппированный)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.4, depth=1.5, location=(0, 0, -1.5))
    neck = bpy.context.active_object
    neck.name = "AlienNeck"
    bpy.ops.object.shade_smooth()

    # 3. Глаза
    def create_eye(x_pos):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=(x_pos, -0.7, 0.2))
        eye = bpy.context.active_object
        eye.scale = (1, 0.5, 1.5)
        eye.rotation_euler = (0, 0.3, 0)
        bpy.ops.object.shade_smooth()
        
        # Материал глаз
        mat = bpy.data.materials.new(name="EyeMat")
        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        nodes["Principled BSDF"].inputs['Base Color'].default_value = (0, 0, 0, 1)
        nodes["Principled BSDF"].inputs['Roughness'].default_value = 0.05
        eye.data.materials.append(mat)
    
    create_eye(0.35)
    create_eye(-0.35)

    # 4. Материал кожи
    skin_mat = bpy.data.materials.new(name="SkinMat")
    skin_mat.use_nodes = True
    nodes = skin_mat.node_tree.nodes
    # Серо-зеленый (RGB)
    nodes["Principled BSDF"].inputs['Base Color'].default_value = (0.2, 0.3, 0.25, 1)
    nodes["Principled BSDF"].inputs['Roughness'].default_value = 0.65
    head.data.materials.append(skin_mat)
    neck.data.materials.append(skin_mat)

    # 5. Свет
    # Ключевой
    bpy.ops.object.light_add(type='AREA', location=(2, -2, 2))
    light1 = bpy.context.active_object
    light1.data.energy = 500
    light1.data.color = (1, 0.9, 0.8) # Теплый
    
    # Контровой
    bpy.ops.object.light_add(type='AREA', location=(-2, 2, 2))
    light2 = bpy.context.active_object
    light2.data.energy = 300
    light2.data.color = (0.7, 0.8, 1) # Холодный
    
    # Заполняющий
    bpy.ops.object.light_add(type='AREA', location=(0, -3, 0))
    light3 = bpy.context.active_object
    light3.data.energy = 100

    # Камера
    bpy.ops.object.camera_add(location=(3, -3, 1), rotation=(1.1, 0, 0.78))
    bpy.context.scene.camera = bpy.context.active_object

    # 6. Рендер и экспорт
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.image_settings.file_format = 'PNG'
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 1024
    
    # ИСПОЛЬЗУЕМ АБСОЛЮТНЫЕ ПУТИ
    output_dir = "D:/-blender-3d-assets"
    
    # Рендер
    file_path = os.path.join(output_dir, "renders", "alien_preview.png")
    scene.render.filepath = file_path
    bpy.ops.render.render(write_still=True)
    print(f"Render saved to: {file_path}")
    
    # Экспорт
    blend_path = os.path.join(output_dir, "models", "alien.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"Blend saved to: {blend_path}")
    
    gltf_path = os.path.join(output_dir, "models", "alien.glb")
    bpy.ops.export_scene.gltf(filepath=gltf_path)
    print(f"GLB saved to: {gltf_path}")

create_alien()
