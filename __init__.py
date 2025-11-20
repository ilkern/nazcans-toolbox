
bl_info = {
    "name": "Nazcan's Toolbox",
    "author": "İlker Nazcan",
    "version": (1, 0, 0),
    "blender": (4, 0, 0),
    "location": "View3D > N Panel > Nazcan's Toolbox",
    "description": "Fast Transform, Snapping, UV Tools, LOD Tools, Mirror and Simplified Normal Editing.",
    "category": "3D View",
}

import bpy
import mathutils
import math

# --- HELPER: FORCE UI UPDATE ---
def force_ui_update(context):
    for area in context.screen.areas:
        if area.type in ['VIEW_3D', 'PROPERTIES', 'OUTLINER']:
            area.tag_redraw()

# --- PROPERTIES ---
class NAZCAN_Properties(bpy.types.PropertyGroup):
    # UI State
    show_transform_panel: bpy.props.BoolProperty(name="Transform", default=False)
    
    # UV
    uv_target_id: bpy.props.IntProperty(name="UV ID", default=0, min=0)
    uv_rename_name: bpy.props.StringProperty(name="New Name", default="")
    uv_new_add_name: bpy.props.StringProperty(name="Add Name", default="")
    uv_packing_method: bpy.props.EnumProperty(
        name="Packing",
        items=[
            ('COPY', "Copy Active", "Creates a new UV map copying the active one"),
            ('SMART', "Smart UV Project", "Creates a new UV map and applies Smart Project"),
            ('LIGHTMAP', "Lightmap Pack", "Creates a new UV map and applies Lightmap Pack"),
        ],
        default='COPY'
    )
    
    # Mirror
    mirror_x: bpy.props.BoolProperty(name="X", default=True)
    mirror_y: bpy.props.BoolProperty(name="Y", default=False)
    mirror_z: bpy.props.BoolProperty(name="Z", default=False)
    mirror_clip: bpy.props.BoolProperty(name="Clipping", default=True)


# --- SIMPLIFIED WEIGHTED NORMAL OPERATOR ---
class NAZCAN_OT_AddWeightedNormal(bpy.types.Operator):
    """Add Nazcan's Weighted Normal (Object Mode Only)"""
    bl_idname = "nazcan.add_weighted_normal"
    bl_label = "Add Nazcan's Weighted Normal"
    bl_options = {'REGISTER', 'UNDO'}
    
    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT' and context.selected_objects

    def execute(self, context):
        selected_objects = [obj for obj in context.selected_objects if obj.type == 'MESH']
        
        for obj in selected_objects:
            context.view_layer.objects.active = obj
            
            # 1. Shade Smooth
            bpy.ops.object.shade_smooth()
            
            # 2. Clean old modifier
            for mod in obj.modifiers:
                if mod.type == 'WEIGHTED_NORMAL':
                    obj.modifiers.remove(mod)

            # 3. Add New Modifier
            mod = obj.modifiers.new(name="Nazcan's WeightedNormal", type='WEIGHTED_NORMAL')
            mod.keep_sharp = True 
            mod.weight = 50 
            mod.thresh = 0.01
            
            try:
                mod.weighting_mode = 'FACE_AREA'
            except AttributeError:
                try:
                    mod.weight_mode = 'FACE_AREA'
                except AttributeError:
                    pass 

        self.report({'INFO'}, "Added Nazcan's Weighted Normal")
        return {'FINISHED'}

class NAZCAN_OT_ClearCustomNormals(bpy.types.Operator):
    """Clear Custom Split Normals Data & Modifiers"""
    bl_idname = "nazcan.clear_custom_normals"
    bl_label = "Clear Custom Normals"
    bl_options = {'REGISTER', 'UNDO'}
    
    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT' and context.selected_objects

    def execute(self, context):
        for obj in context.selected_objects:
            if obj.type == 'MESH':
                context.view_layer.objects.active = obj
                bpy.ops.mesh.customdata_custom_splitnormals_clear()
                for mod in obj.modifiers:
                    if mod.type == 'WEIGHTED_NORMAL' or (mod.type == 'DATA_TRANSFER' and ("Nazcan" in mod.name or "YAVNE" in mod.name)):
                        obj.modifiers.remove(mod)
                        
        self.report({'INFO'}, "Cleared Custom Normals & Modifiers.")
        return {'FINISHED'}


# --- APPLY TRANSFORM OPERATORS ---
class NAZCAN_OT_ApplyRotScale(bpy.types.Operator):
    bl_idname = "nazcan.apply_rot_scale"
    bl_label = "Apply Rot & Scale"
    bl_options = {'REGISTER', 'UNDO'}
    def execute(self, context):
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        return {'FINISHED'}

class NAZCAN_OT_ApplyAllTransforms(bpy.types.Operator):
    bl_idname = "nazcan.apply_all_transforms"
    bl_label = "Apply All Transforms"
    bl_options = {'REGISTER', 'UNDO'}
    def execute(self, context):
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        return {'FINISHED'}

# --- MIRROR OPERATOR ---
class NAZCAN_OT_AddMirror(bpy.types.Operator):
    bl_idname = "nazcan.add_mirror"
    bl_label = "Add Mirror"
    bl_options = {'REGISTER', 'UNDO'}
    def execute(self, context):
        props = context.scene.nazcan_props
        for obj in context.selected_objects:
            if obj.type == 'MESH':
                context.view_layer.objects.active = obj
                for mod in obj.modifiers:
                    if mod.type == 'MIRROR' and "Nazcan's" in mod.name:
                        obj.modifiers.remove(mod)
                mod = obj.modifiers.new(name="Nazcan's Mirror", type='MIRROR')
                mod.use_axis[0] = props.mirror_x
                mod.use_axis[1] = props.mirror_y
                mod.use_axis[2] = props.mirror_z
                mod.use_clip = props.mirror_clip
                bpy.ops.object.modifier_move_to_index(modifier=mod.name, index=0)
        return {'FINISHED'}

# --- TRANSFER OPERATOR ---
class NAZCAN_OT_TransferNormals(bpy.types.Operator):
    bl_idname = "nazcan.transfer_normals"
    bl_label = "Transfer Normals"
    bl_options = {'REGISTER', 'UNDO'}
    @classmethod
    def poll(cls, context): return len(context.selected_objects) > 1 and context.active_object
    def execute(self, context):
        source = context.active_object
        targets = [o for o in context.selected_objects if o != source and o.type == 'MESH']
        if not targets: return {'CANCELLED'}
        for obj in targets:
            for mod in obj.modifiers:
                if mod.type == 'DATA_TRANSFER' and "Nazcan's" in mod.name: obj.modifiers.remove(mod)
            mod = obj.modifiers.new(name="Nazcan's Transfer", type='DATA_TRANSFER')
            mod.object = source
            mod.use_loop_data = True
            mod.data_types_loops = {'CUSTOM_NORMAL'}
            mod.loop_mapping = 'POLYINTERP_NEAREST'
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.context.view_layer.objects.active = source
        return {'FINISHED'}

# --- LOD OPERATOR ---
class NAZCAN_OT_LOD_Visibility(bpy.types.Operator):
    bl_idname = "nazcan.lod_visibility"
    bl_label = "Set LOD Visibility"
    mode: bpy.props.StringProperty() 
    def execute(self, context):
        reset_monitors = (self.mode == 'ALL')
        for obj in context.view_layer.objects:
            name_lower = obj.name.lower()
            should_be_visible = False
            if self.mode == 'ALL': should_be_visible = True
            elif self.mode == 'EMPTY':
                if obj.type == 'EMPTY': should_be_visible = True
            elif self.mode == 'PROXY':
                if "shadowproxy" in name_lower: should_be_visible = True
            elif self.mode.startswith('LOD'):
                suffix = "_" + self.mode.lower()
                if name_lower.endswith(suffix): should_be_visible = True
            obj.hide_set(not should_be_visible)
            if reset_monitors: obj.hide_viewport = False
        force_ui_update(context)
        return {'FINISHED'}

# --- EXISTING OPERATORS ---
class NAZCAN_OT_ObjNameToDataName(bpy.types.Operator):
    bl_idname = "nazcan.obj_name_to_data_name"
    bl_label = "Obj Name -> Data Name"
    def execute(self, context):
        count = 0
        for obj in context.selected_objects:
            if obj.data:
                obj.data.name = obj.name
                count += 1
        force_ui_update(context)
        return {'FINISHED'}

class NAZCAN_OT_RemoveAllMaterials(bpy.types.Operator):
    bl_idname = "nazcan.remove_all_materials"
    bl_label = "Remove All Materials"
    bl_options = {'REGISTER', 'UNDO'}
    def execute(self, context):
        count = 0
        for obj in context.selected_editable_objects:
            if obj.data and hasattr(obj.data, "materials"):
                obj.data.materials.clear()
                count += 1
        force_ui_update(context)
        return {'FINISHED'}

class NAZCAN_OT_RemoveUnusedMaterials(bpy.types.Operator):
    bl_idname = "nazcan.remove_unused_materials"
    bl_label = "Remove Unused Slots"
    bl_options = {'REGISTER', 'UNDO'}
    def execute(self, context):
        if context.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
        try: bpy.ops.object.material_slot_remove_unused()
        except: pass
        force_ui_update(context)
        return {'FINISHED'}

class NAZCAN_OT_RenameUV(bpy.types.Operator):
    bl_idname = "nazcan.rename_uv"
    bl_label = "Rename UV"
    def execute(self, context):
        props = context.scene.nazcan_props
        target_id = props.uv_target_id
        new_name = props.uv_rename_name
        if not new_name: return {'CANCELLED'}
        for obj in context.selected_objects:
            if obj.type == 'MESH' and obj.data.uv_layers:
                if len(obj.data.uv_layers) > target_id:
                    obj.data.uv_layers[target_id].name = new_name
        force_ui_update(context)
        return {'FINISHED'}

class NAZCAN_OT_RemoveUV(bpy.types.Operator):
    bl_idname = "nazcan.remove_uv"
    bl_label = "Remove UV"
    def execute(self, context):
        props = context.scene.nazcan_props
        target_id = props.uv_target_id
        for obj in context.selected_objects:
            if obj.type == 'MESH' and obj.data.uv_layers:
                if len(obj.data.uv_layers) > target_id:
                    obj.data.uv_layers.remove(obj.data.uv_layers[target_id])
        force_ui_update(context)
        return {'FINISHED'}

class NAZCAN_OT_SetActiveUV(bpy.types.Operator):
    bl_idname = "nazcan.set_active_uv"
    bl_label = "Set Active UV"
    def execute(self, context):
        props = context.scene.nazcan_props
        target_id = props.uv_target_id
        for obj in context.selected_objects:
            if obj.type == 'MESH' and obj.data.uv_layers:
                if len(obj.data.uv_layers) > target_id:
                    obj.data.uv_layers.active_index = target_id
        force_ui_update(context)
        return {'FINISHED'}

class NAZCAN_OT_AddUV(bpy.types.Operator):
    bl_idname = "nazcan.add_uv"
    bl_label = "Add UV"
    def execute(self, context):
        props = context.scene.nazcan_props
        new_name = props.uv_new_add_name
        method = props.uv_packing_method
        selected_meshes = [o for o in context.selected_objects if o.type == 'MESH']
        if not selected_meshes: return {'CANCELLED'}
        for obj in selected_meshes:
            new_layer = obj.data.uv_layers.new(name=new_name if new_name else "UVMap")
            if new_layer: new_layer.active = True
        if method in {'SMART', 'LIGHTMAP'}:
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            if method == 'SMART': bpy.ops.uv.smart_project()
            elif method == 'LIGHTMAP': bpy.ops.uv.lightmap_pack()
            bpy.ops.object.mode_set(mode='OBJECT')
        force_ui_update(context)
        return {'FINISHED'}

class NAZCAN_OT_ClearUVMaps(bpy.types.Operator):
    bl_idname = "nazcan.clear_uv_maps"
    bl_label = "Clear UV Maps"
    def execute(self, context):
        for obj in context.selected_objects:
            if obj.type == 'MESH':
                while obj.data.uv_layers:
                    obj.data.uv_layers.remove(obj.data.uv_layers[0])
        force_ui_update(context)
        return {'FINISHED'}

class NAZCAN_OT_MarkSeamsFromUV(bpy.types.Operator):
    bl_idname = "nazcan.mark_seams_uv"
    bl_label = "Mark Seams from UV"
    def execute(self, context):
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.seams_from_islands()
        bpy.ops.object.mode_set(mode='OBJECT')
        return {'FINISHED'}

class NAZCAN_OT_OriginToBottom(bpy.types.Operator):
    bl_idname = "nazcan.origin_to_bottom"
    bl_label = "Origin to Bottom"
    bl_options = {'REGISTER', 'UNDO'}
    def execute(self, context):
        saved_cursor_loc = context.scene.cursor.location.copy()
        for obj in context.selected_objects:
            if obj.type == 'MESH':
                mw = obj.matrix_world
                local_bbox_center = 0.125 * sum((mathutils.Vector(b) for b in obj.bound_box), mathutils.Vector())
                world_bbox_center = mw @ local_bbox_center
                world_corners = [mw @ mathutils.Vector(b) for b in obj.bound_box]
                min_z = min([v.z for v in world_corners])
                context.scene.cursor.location = mathutils.Vector((world_bbox_center.x, world_bbox_center.y, min_z))
                bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
        context.scene.cursor.location = saved_cursor_loc
        return {'FINISHED'}

# --- PANELS ---

class NAZCAN_PT_MainPanel(bpy.types.Panel):
    """Transform, Snap and UV Panel"""
    bl_label = "Nazcan's Toolbox"
    bl_idname = "NAZCAN_PT_main_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Nazcan's Toolbox" 

    def draw(self, context):
        layout = self.layout
        scene = context.scene
        props = context.scene.nazcan_props
        tool_settings = context.tool_settings
        
        # --- 0. TRANSFORM DATA ---
        box = layout.box()
        row = box.row()
        row.alignment = 'LEFT'
        icon = 'TRIA_DOWN' if props.show_transform_panel else 'TRIA_RIGHT'
        row.prop(props, "show_transform_panel", text="Transform Data", icon=icon, emboss=False)

        if props.show_transform_panel:
            if context.object:
                obj = context.object
                col = box.column()
                col.prop(obj, "location")
                if obj.rotation_mode == 'QUATERNION':
                    col.prop(obj, "rotation_quaternion", text="Rotation")
                elif obj.rotation_mode == 'AXIS_ANGLE':
                    col.prop(obj, "rotation_axis_angle", text="Rotation")
                else:
                    col.prop(obj, "rotation_euler", text="Rotation")
                col.prop(obj, "rotation_mode", text="")
                col.prop(obj, "scale")
                col.prop(obj, "dimensions")
        
        # 1. Transform Orientation
        box = layout.box()
        box.label(text="Transform Orientation", icon='ORIENTATION_GLOBAL')
        orient_slot = scene.transform_orientation_slots[0]
        row1 = box.row(align=True)
        row1.prop_enum(orient_slot, "type", "GLOBAL")
        row1.prop_enum(orient_slot, "type", "LOCAL")
        row1.prop_enum(orient_slot, "type", "NORMAL")
        row2 = box.row(align=True)
        row2.prop_enum(orient_slot, "type", "GIMBAL")
        row2.prop_enum(orient_slot, "type", "VIEW")
        row2.prop_enum(orient_slot, "type", "CURSOR")
        row3 = box.row(align=True)
        row3.prop_enum(orient_slot, "type", "PARENT")
        
        box.separator()
        box.label(text="Pivot Point", icon='PIVOT_CURSOR')
        row_p1 = box.row(align=True)
        row_p1.prop_enum(tool_settings, "transform_pivot_point", "BOUNDING_BOX_CENTER")
        row_p1.prop_enum(tool_settings, "transform_pivot_point", "CURSOR")
        row_p1.prop_enum(tool_settings, "transform_pivot_point", "INDIVIDUAL_ORIGINS")
        row_p2 = box.row(align=True)
        row_p2.prop_enum(tool_settings, "transform_pivot_point", "MEDIAN_POINT")
        row_p2.prop_enum(tool_settings, "transform_pivot_point", "ACTIVE_ELEMENT")
        box.prop(tool_settings, "use_transform_pivot_point_align", text="Align Rotation", toggle=True)
        
        # 2. Snap Settings
        box = layout.box()
        row = box.row()
        row.label(text="Snap Settings", icon='SNAP_ON')
        row.prop(tool_settings, "use_snap", text="Active", toggle=True)
        
        col = box.column()
        col.separator()
        col.label(text="Snap Base:")
        row = col.row(align=True)
        row.prop(tool_settings, "snap_target", expand=True)
        col.separator()
        col.label(text="Snap To:")
        col.prop(tool_settings, "snap_elements", expand=True)
        col.separator()
        col.prop(tool_settings, "use_snap_backface_culling", text="Backface Culling")
        col.prop(tool_settings, "use_snap_align_rotation", text="Align Rot")
        
        # Snap Operations
        box = layout.box()
        box.label(text="Snap Operations", icon='SNAP_PEEL_OBJECT')
        row = box.row(align=True)
        row.operator("view3d.snap_selected_to_grid", text="Sel to Grid")
        row.operator("view3d.snap_selected_to_cursor", text="Sel to Cursor").use_offset = False
        row = box.row(align=True)
        row.operator("view3d.snap_selected_to_active", text="Sel to Active")
        row.operator("view3d.snap_selected_to_cursor", text="Sel to Cur (Offset)").use_offset = True
        box.separator()
        row = box.row(align=True)
        row.operator("view3d.snap_cursor_to_selected", text="Cur to Selected")
        row.operator("view3d.snap_cursor_to_center", text="Cur to World")
        row = box.row(align=True)
        row.operator("view3d.snap_cursor_to_grid", text="Cur to Grid")
        row.operator("view3d.snap_cursor_to_active", text="Cur to Active")

        # Origin Tools
        box = layout.box()
        box.label(text="Set Origin", icon='OBJECT_ORIGIN')
        col = box.column(align=True)
        col.operator("object.origin_set", text="Geometry to Origin").type = 'GEOMETRY_ORIGIN'
        col.operator("object.origin_set", text="Origin to Geometry").type = 'ORIGIN_GEOMETRY'
        col.operator("nazcan.origin_to_bottom", text="Origin to Bottom", icon='TRIA_DOWN')
        col.operator("object.origin_set", text="Origin to 3D Cursor").type = 'ORIGIN_CURSOR'
        
        # --- MIRROR & TRANSFORMS ---
        box = layout.box()
        box.label(text="Mirror", icon='MOD_MIRROR')
        row = box.row(align=True)
        row.prop(props, "mirror_x", text="X", toggle=True)
        row.prop(props, "mirror_y", text="Y", toggle=True)
        row.prop(props, "mirror_z", text="Z", toggle=True)
        box.prop(props, "mirror_clip", text="Clipping")
        box.operator("nazcan.add_mirror", text="Add Nazcan's Mirror", icon='ADD')
        
        # APPLY TRANSFORMS
        box.separator()
        col = box.column(align=True)
        col.operator("nazcan.apply_rot_scale", text="Apply Rot & Scale", icon='CHECKMARK')
        col.operator("nazcan.apply_all_transforms", text="Apply All Transforms", icon='CHECKMARK')
        
        # --- WEIGHTED NORMAL (SIMPLIFIED) ---
        box = layout.box()
        box.label(text="Weighted Normal", icon='NORMALS_VERTEX_FACE')
        col = box.column(align=True)
        col.operator("nazcan.add_weighted_normal", text="Add Nazcan's Weighted Normal", icon='MOD_NORMALEDIT')
        
        col.separator()
        col.operator("nazcan.clear_custom_normals", text="Clear Custom Normals", icon='X')

        # 3. UV Tools
        box = layout.box()
        box.label(text="UV Tools", icon='UV')
        row = box.row()
        row.prop(context.scene.nazcan_props, "uv_target_id")
        row = box.row(align=True)
        row.prop(context.scene.nazcan_props, "uv_rename_name", text="")
        row.operator("nazcan.rename_uv", text="Rename UV")
        box.operator("nazcan.remove_uv", text="Remove UV")
        box.operator("nazcan.set_active_uv", text="Set Active UV")
        box.separator()
        col = box.column(align=True)
        row = col.row(align=True)
        row.prop(context.scene.nazcan_props, "uv_new_add_name", text="")
        row.operator("nazcan.add_uv", text="Add UV")
        col.prop(context.scene.nazcan_props, "uv_packing_method", text="Packing")
        box.separator()
        col = box.column(align=True)
        col.operator("nazcan.clear_uv_maps", text="Clear UV Maps")
        col.operator("nazcan.mark_seams_uv", text="Mark Seams from UV")

class NAZCAN_PT_LODTools(bpy.types.Panel):
    """LOD Visibility Tools"""
    bl_label = "LOD Tools"
    bl_idname = "NAZCAN_PT_lod_tools"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Nazcan's Toolbox"
    
    def draw(self, context):
        layout = self.layout
        col = layout.column(align=True)
        col.label(text="Visibility (Scene Wide):")
        col.operator("nazcan.lod_visibility", text="Show Only LOD0", icon='HIDE_OFF').mode = 'LOD0'
        col.operator("nazcan.lod_visibility", text="Show Only LOD1", icon='HIDE_OFF').mode = 'LOD1'
        col.operator("nazcan.lod_visibility", text="Show Only LOD2", icon='HIDE_OFF').mode = 'LOD2'
        col.operator("nazcan.lod_visibility", text="Show Only LOD3", icon='HIDE_OFF').mode = 'LOD3'
        col.separator()
        col.operator("nazcan.lod_visibility", text="Show Only ShadowProxies", icon='HIDE_OFF').mode = 'PROXY'
        col.operator("nazcan.lod_visibility", text="Show Only Empties", icon='HIDE_OFF').mode = 'EMPTY'
        col.separator()
        col.operator("nazcan.lod_visibility", text="Show All LODs", icon='HIDE_OFF').mode = 'ALL'
        
        layout.separator() 
        layout.label(text="\\m/ Schecter Galata's Visibility Vision", icon='SOLO_ON') 
        

class NAZCAN_PT_OtherTools(bpy.types.Panel):
    """Separate panel for other utilities"""
    bl_label = "Other Tools"
    bl_idname = "NAZCAN_PT_other_tools"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Nazcan's Toolbox"
    
    def draw(self, context):
        layout = self.layout
        
        # --- Object Naming Section ---
        layout.label(text="Object Naming:")
        col = layout.column(align=True)
        col.operator("nazcan.obj_name_to_data_name", icon='FILE_REFRESH')
        
        layout.separator()
        
        # --- Material Clean Up Section ---
        layout.label(text="Material Clean Up:")
        col = layout.column(align=True)
        col.operator("nazcan.remove_unused_materials", icon='BRUSH_DATA', text="Remove Unused Slots")
        col.operator("nazcan.remove_all_materials", icon='TRASH', text="Remove All Materials")
        
        layout.separator()
        row = layout.row()
        row.alignment = 'CENTER'
        row.label(text="Created by Nazcan", icon='BLENDER')

# --- REGISTRATION ---

classes = (
    NAZCAN_Properties,
    NAZCAN_OT_LOD_Visibility,
    NAZCAN_OT_ObjNameToDataName,
    NAZCAN_OT_RemoveAllMaterials,
    NAZCAN_OT_RemoveUnusedMaterials,
    NAZCAN_OT_RenameUV,
    NAZCAN_OT_RemoveUV,
    NAZCAN_OT_SetActiveUV,
    NAZCAN_OT_AddUV,
    NAZCAN_OT_ClearUVMaps,
    NAZCAN_OT_MarkSeamsFromUV,
    NAZCAN_OT_OriginToBottom,
    NAZCAN_OT_AddWeightedNormal,
    NAZCAN_OT_TransferNormals, 
    NAZCAN_OT_ClearCustomNormals, 
    NAZCAN_OT_AddMirror,
    NAZCAN_OT_ApplyRotScale,
    NAZCAN_OT_ApplyAllTransforms,
    NAZCAN_PT_MainPanel,
    NAZCAN_PT_LODTools,
    NAZCAN_PT_OtherTools
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.nazcan_props = bpy.props.PointerProperty(type=NAZCAN_Properties)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
    del bpy.types.Scene.nazcan_props

if __name__ == "__main__":
    register()
