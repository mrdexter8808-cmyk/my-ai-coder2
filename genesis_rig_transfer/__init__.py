bl_info = {
    "name": "Genesis Rig Transfer",
    "author": "Senior Python Developer",
    "version": (1, 0, 0),
    "blender": (4, 2, 0),
    "location": "View3D > Sidebar > Genesis Rig",
    "description": "Transfer skeleton and weights from DAZ Genesis 2 Female to target mesh with auto-scaling",
    "warning": "",
    "doc_url": "",
    "category": "Rigging",
}

import bpy
from bpy.types import Operator, Panel
from bpy.props import StringProperty


class TransferGenesisRigOperator(Operator):
    bl_idname = "object.transfer_genesis_rig"
    bl_label = "Transfer Rig & Weights"
    bl_description = "Transfer skeleton and weights from Genesis 2 Female to target mesh with auto-scaling"
    bl_options = {'REGISTER', 'UNDO'}

    source_armature_name: StringProperty(
        name="Source Armature",
        default="Genesis2Female",
        description="Name of the source armature object"
    )
    
    source_mesh_name: StringProperty(
        name="Source Mesh",
        default="Genesis2Female.Shape",
        description="Name of the source mesh object (for weights)"
    )

    def execute(self, context):
        # Get target mesh (active object)
        target_mesh = context.active_object
        
        # Error handling: Check if target mesh is selected
        if target_mesh is None or target_mesh.type != 'MESH':
            self.report({'ERROR'}, "No target mesh selected. Please select a mesh object.")
            return {'CANCELLED'}
        
        # Find source objects
        source_armature = bpy.data.objects.get(self.source_armature_name)
        source_mesh = bpy.data.objects.get(self.source_mesh_name)
        
        # Error handling: Check if source objects exist
        if source_armature is None:
            self.report({'ERROR'}, f"Source armature '{self.source_armature_name}' not found.")
            return {'CANCELLED'}
        
        if source_mesh is None:
            self.report({'ERROR'}, f"Source mesh '{self.source_mesh_name}' not found.")
            return {'CANCELLED'}
        
        if source_armature.type != 'ARMATURE':
            self.report({'ERROR'}, f"'{self.source_armature_name}' is not an armature.")
            return {'CANCELLED'}
        
        if source_mesh.type != 'MESH':
            self.report({'ERROR'}, f"'{self.source_mesh_name}' is not a mesh.")
            return {'CANCELLED'}
        
        # Store original selection
        original_selected = [obj for obj in context.selected_objects]
        original_active = context.active_object
        
        try:
            # STEP 1: ANALYZE DIMENSIONS AND CALCULATE SCALE FACTOR
            target_dims = target_mesh.dimensions
            source_dims = source_mesh.dimensions
            
            # Use Z-axis (height) for scale calculation as characters stand vertically
            if source_dims.z == 0:
                self.report({'ERROR'}, "Source mesh has zero height. Cannot calculate scale factor.")
                return {'CANCELLED'}
            
            scale_factor = target_dims.z / source_dims.z
            
            # Warning for extreme scale factors
            if scale_factor < 0.1 or scale_factor > 10.0:
                self.report({'WARNING'}, f"Extreme scale factor detected: {scale_factor:.4f}. Proceeding with caution.")
            
            self.report({'INFO'}, f"Auto-scale factor: {scale_factor:.4f}")
            
            # STEP 2: CREATE AND SCALE ARMATURE DUPLICATE
            # Duplicate the source armature
            bpy.ops.object.select_all(action='DESELECT')
            source_armature.select_set(True)
            context.view_layer.objects.active = source_armature
            
            bpy.ops.object.duplicate()
            duplicated_armature = context.active_object
            duplicated_armature.name = "Genesis2_Rig_Scaled"
            
            # Apply current scale to get base scale
            current_scale = duplicated_armature.scale.copy()
            
            # Calculate new scale
            new_scale = (
                current_scale.x * scale_factor,
                current_scale.y * scale_factor,
                current_scale.z * scale_factor
            )
            
            # Apply new scale
            duplicated_armature.scale = new_scale
            
            # Apply transformations (scale and rotation)
            bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
            
            self.report({'INFO'}, f"Armature scaled and transformations applied.")
            
            # STEP 3: TRANSFER WEIGHTS USING DATA TRANSFER MODIFIER
            # Select target mesh
            bpy.ops.object.select_all(action='DESELECT')
            target_mesh.select_set(True)
            context.view_layer.objects.active = target_mesh
            
            # Add Data Transfer modifier
            data_transfer_mod = target_mesh.modifiers.new(name="DataTransfer_Weights", type='DATA_TRANSFER')
            data_transfer_mod.source = source_mesh
            data_transfer_mod.use_vert_data = True
            data_transfer_mod.vert_mapping = 'NEAREST_POLYGON_INTERPOLATED'
            data_transfer_mod.data_types = {'VERTEX_GROUPS'}
            
            # Apply the modifier
            bpy.ops.object.modifier_apply(modifier=data_transfer_mod.name)
            
            self.report({'INFO'}, "Weights transferred successfully.")
            
            # STEP 4: PARENT TARGET MESH TO NEW ARMATURE
            # Select target mesh first, then armature
            bpy.ops.object.select_all(action='DESELECT')
            target_mesh.select_set(True)
            duplicated_armature.select_set(True)
            context.view_layer.objects.active = target_mesh
            
            # Parent with ARMATURE type
            bpy.ops.object.parent_set(type='ARMATURE', keepTransform=True)
            
            self.report({'INFO'}, f"Rig transferred. Auto-scaled by factor {scale_factor:.4f}. Weights applied.")
            
        except Exception as e:
            self.report({'ERROR'}, f"Error during transfer: {str(e)}")
            # Restore original selection
            bpy.ops.object.select_all(action='DESELECT')
            for obj in original_selected:
                obj.select_set(True)
            if original_active:
                context.view_layer.objects.active = original_active
            return {'CANCELLED'}
        
        finally:
            # Restore original selection
            bpy.ops.object.select_all(action='DESELECT')
            for obj in original_selected:
                obj.select_set(True)
            if original_active:
                context.view_layer.objects.active = original_active
        
        return {'FINISHED'}


class GENESIS_PT_TransferPanel(Panel):
    bl_label = "Genesis Rig Transfer"
    bl_idname = "OBJECT_PT_genesis_rig_transfer"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Genesis Rig"

    def draw(self, context):
        layout = self.layout
        
        box = layout.box()
        box.label(text="Source Objects:")
        box.prop(context.scene, "genesis_source_armature_name", text="Armature")
        box.prop(context.scene, "genesis_source_mesh_name", text="Mesh")
        
        layout.separator()
        
        box = layout.box()
        box.label(text="Target:")
        if context.active_object and context.active_object.type == 'MESH':
            box.label(text=f"Selected: {context.active_object.name}", icon='MESH_DATA')
        else:
            box.label(text="No mesh selected", icon='ERROR')
        
        layout.separator()
        
        op = layout.operator("object.transfer_genesis_rig", icon='ARMATURE_DATA')
        op.source_armature_name = context.scene.genesis_source_armature_name
        op.source_mesh_name = context.scene.genesis_source_mesh_name
        
        layout.separator()
        
        box = layout.box()
        box.label(text="Instructions:", icon='INFO')
        box.scale_y = 0.7
        box.label(text="1. Import Genesis 2 Female")
        box.label(text="2. Select target mesh (child/teen)")
        box.label(text="3. Click 'Transfer Rig & Weights'")


def update_source_armature(self, context):
    pass


def update_source_mesh(self, context):
    pass


classes = (
    TransferGenesisRigOperator,
    GENESIS_PT_TransferPanel,
)


def register():
    bpy.types.Scene.genesis_source_armature_name = StringProperty(
        name="Source Armature Name",
        default="Genesis2Female",
        update=update_source_armature
    )
    bpy.types.Scene.genesis_source_mesh_name = StringProperty(
        name="Source Mesh Name",
        default="Genesis2Female.Shape",
        update=update_source_mesh
    )
    
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
    
    del bpy.types.Scene.genesis_source_armature_name
    del bpy.types.Scene.genesis_source_mesh_name


if __name__ == "__main__":
    register()
