# Genesis 2 Auto-Rigger Plugin for Blender 4.2
# Automatically creates skeleton and transfers weights from Genesis 2 to any target mesh

bl_info = {
    "name": "Genesis 2 Auto-Rigger",
    "author": "AI Developer",
    "version": (1, 0, 0),
    "blender": (4, 2, 0),
    "location": "View3D > Sidebar > Genesis 2 Rig",
    "description": "Auto-rig any mesh with Genesis 2 skeleton and weight transfer",
    "category": "Rigging",
}

import bpy
from bpy.types import Operator, Panel
from mathutils import Vector

# Strict bone dictionary as specified
GENESIS2_BONES = {
    # Spine and Pelvis
    "hip": {"parent": None},
    "pelvis": {"parent": "hip"},
    "abdomen": {"parent": "pelvis"},
    "abdomen2": {"parent": "abdomen"},
    "chest": {"parent": "abdomen2"},
    "neck": {"parent": "chest"},
    "head": {"parent": "neck"},
    
    # Legs (Left)
    "lThigh": {"parent": "pelvis"},
    "lShin": {"parent": "lThigh"},
    "lFoot": {"parent": "lShin"},
    "lToe": {"parent": "lFoot"},
    "lBigToe": {"parent": "lToe"},
    "lSmallToe1": {"parent": "lToe"},
    "lSmallToe2": {"parent": "lSmallToe1"},
    "lSmallToe3": {"parent": "lSmallToe2"},
    "lSmallToe4": {"parent": "lSmallToe3"},
    
    # Legs (Right)
    "rThigh": {"parent": "pelvis"},
    "rShin": {"parent": "rThigh"},
    "rFoot": {"parent": "rShin"},
    "rToe": {"parent": "rFoot"},
    "rBigToe": {"parent": "rToe"},
    "rSmallToe1": {"parent": "rToe"},
    "rSmallToe2": {"parent": "rSmallToe1"},
    "rSmallToe3": {"parent": "rSmallToe2"},
    "rSmallToe4": {"parent": "rSmallToe3"},
    
    # Arms and Collar (Left)
    "lCollar": {"parent": "chest"},
    "lShldr": {"parent": "lCollar"},
    "lForeArm": {"parent": "lShldr"},
    "lHand": {"parent": "lForeArm"},
    # Fingers Left
    "lThumb1": {"parent": "lHand"},
    "lThumb2": {"parent": "lThumb1"},
    "lCarpal1": {"parent": "lHand"},
    "lIndex1": {"parent": "lCarpal1"},
    "lIndex2": {"parent": "lIndex1"},
    "lIndex3": {"parent": "lIndex2"},
    "lMid1": {"parent": "lCarpal1"},
    "lMid2": {"parent": "lMid1"},
    "lMid3": {"parent": "lMid2"},
    "lCarpal2": {"parent": "lHand"},
    "lRing1": {"parent": "lCarpal2"},
    "lRing2": {"parent": "lRing1"},
    "lRing3": {"parent": "lRing2"},
    "lPinky1": {"parent": "lCarpal2"},
    "lPinky2": {"parent": "lPinky1"},
    "lPinky3": {"parent": "lPinky2"},
    
    # Arms and Collar (Right)
    "rCollar": {"parent": "chest"},
    "rShldr": {"parent": "rCollar"},
    "rForeArm": {"parent": "rShldr"},
    "rHand": {"parent": "rForeArm"},
    # Fingers Right
    "rThumb1": {"parent": "rHand"},
    "rThumb2": {"parent": "rThumb1"},
    "rCarpal1": {"parent": "rHand"},
    "rIndex1": {"parent": "rCarpal1"},
    "rIndex2": {"parent": "rIndex1"},
    "rIndex3": {"parent": "rIndex2"},
    "rMid1": {"parent": "rCarpal1"},
    "rMid2": {"parent": "rMid1"},
    "rMid3": {"parent": "rMid2"},
    "rCarpal2": {"parent": "rHand"},
    "rRing1": {"parent": "rCarpal2"},
    "rRing2": {"parent": "rRing1"},
    "rRing3": {"parent": "rRing2"},
    "rPinky1": {"parent": "rCarpal2"},
    "rPinky2": {"parent": "rPinky1"},
    "rPinky3": {"parent": "rPinky2"},
    
    # Head and Face
    "lEye": {"parent": "head"},
    "rEye": {"parent": "head"},
    "upperJaw": {"parent": "head"},
    "lowerJaw": {"parent": "head"},
    "tongueBase": {"parent": "lowerJaw"},
    "tongue01": {"parent": "tongueBase"},
    "tongue02": {"parent": "tongue01"},
    "tongue03": {"parent": "tongue02"},
    "tongue04": {"parent": "tongue03"},
    "tongue05": {"parent": "tongue04"},
    "tongueTip": {"parent": "tongue05"},
    
    # Additional
    "rPectoral": {"parent": "chest"},
    "lPectoral": {"parent": "chest"}
}

# Bone length ratios relative to character height (default Genesis 2 ~1.70m)
BONE_LENGTHS = {
    "hip": 0.02,
    "pelvis": 0.08,
    "abdomen": 0.06,
    "abdomen2": 0.06,
    "chest": 0.08,
    "neck": 0.03,
    "head": 0.12,
    
    "lThigh": 0.24,
    "lShin": 0.24,
    "lFoot": 0.12,
    "lToe": 0.05,
    "lBigToe": 0.02,
    "lSmallToe1": 0.015,
    "lSmallToe2": 0.01,
    "lSmallToe3": 0.01,
    "lSmallToe4": 0.01,
    
    "rThigh": 0.24,
    "rShin": 0.24,
    "rFoot": 0.12,
    "rToe": 0.05,
    "rBigToe": 0.02,
    "rSmallToe1": 0.015,
    "rSmallToe2": 0.01,
    "rSmallToe3": 0.01,
    "rSmallToe4": 0.01,
    
    "lCollar": 0.06,
    "lShldr": 0.12,
    "lForeArm": 0.14,
    "lHand": 0.08,
    "lThumb1": 0.03,
    "lThumb2": 0.02,
    "lCarpal1": 0.02,
    "lIndex1": 0.03,
    "lIndex2": 0.02,
    "lIndex3": 0.02,
    "lMid1": 0.03,
    "lMid2": 0.02,
    "lMid3": 0.02,
    "lCarpal2": 0.02,
    "lRing1": 0.03,
    "lRing2": 0.02,
    "lRing3": 0.02,
    "lPinky1": 0.025,
    "lPinky2": 0.015,
    "lPinky3": 0.015,
    
    "rCollar": 0.06,
    "rShldr": 0.12,
    "rForeArm": 0.14,
    "rHand": 0.08,
    "rThumb1": 0.03,
    "rThumb2": 0.02,
    "rCarpal1": 0.02,
    "rIndex1": 0.03,
    "rIndex2": 0.02,
    "rIndex3": 0.02,
    "rMid1": 0.03,
    "rMid2": 0.02,
    "rMid3": 0.02,
    "rCarpal2": 0.02,
    "rRing1": 0.03,
    "rRing2": 0.02,
    "rRing3": 0.02,
    "rPinky1": 0.025,
    "rPinky2": 0.015,
    "rPinky3": 0.015,
    
    "lEye": 0.02,
    "rEye": 0.02,
    "upperJaw": 0.03,
    "lowerJaw": 0.03,
    "tongueBase": 0.02,
    "tongue01": 0.015,
    "tongue02": 0.015,
    "tongue03": 0.015,
    "tongue04": 0.015,
    "tongue05": 0.015,
    "tongueTip": 0.015,
    
    "rPectoral": 0.04,
    "lPectoral": 0.04
}


def get_object_by_type(obj_type):
    """Find object by naming convention"""
    for obj in bpy.data.objects:
        if obj.type == obj_type:
            return obj
    return None


def find_genesis_source():
    """Find Genesis 2 source mesh and armature"""
    source_mesh = None
    source_armature = None
    
    for obj in bpy.data.objects:
        name_lower = obj.name.lower()
        if obj.type == 'MESH':
            if 'genesis' in name_lower and 'shape' in name_lower:
                source_mesh = obj
            elif 'genesis' in name_lower:
                source_mesh = obj
        elif obj.type == 'ARMATURE':
            if 'genesis' in name_lower:
                source_armature = obj
    
    return source_mesh, source_armature


def get_mesh_height(mesh_obj):
    """Calculate mesh height from bounding box"""
    if mesh_obj is None:
        return 0.0
    
    # Get world matrix
    world_matrix = mesh_obj.matrix_world
    
    # Get bounding box corners in world space
    bbox_corners = [world_matrix @ Vector(corner) for corner in mesh_obj.bound_box]
    
    # Calculate height (Z axis)
    z_values = [corner.z for corner in bbox_corners]
    height = max(z_values) - min(z_values)
    
    return height


def calculate_scale_factor(source_mesh, target_mesh, default_height=1.70):
    """Calculate scale factor between source and target"""
    source_height = get_mesh_height(source_mesh)
    target_height = get_mesh_height(target_mesh)
    
    # If source height is too small (import issue), use default
    if source_height < 0.1:
        source_height = default_height
    
    if target_height <= 0:
        return 1.0
    
    return target_height / source_height


def get_bone_position(bone_name, target_mesh, scale_factor):
    """Calculate bone position based on mesh proportions"""
    # Get mesh bounds
    world_matrix = target_mesh.matrix_world
    bbox_corners = [world_matrix @ Vector(corner) for corner in target_mesh.bound_box]
    
    # Calculate center and dimensions
    min_corner = Vector((min(c.x for c in bbox_corners),
                         min(c.y for c in bbox_corners),
                         min(c.z for c in bbox_corners)))
    max_corner = Vector((max(c.x for c in bbox_corners),
                         max(c.y for c in bbox_corners),
                         max(c.z for c in bbox_corners)))
    
    center = (min_corner + max_corner) / 2
    dimensions = max_corner - min_corner
    
    height = dimensions.z
    width = dimensions.x
    depth = dimensions.y
    
    # Base position calculations relative to mesh center
    base_z = min_corner.z
    
    # Position mapping for different bones
    if bone_name == "hip":
        pos = Vector((center.x, center.y, base_z + height * 0.52))
    elif bone_name == "pelvis":
        pos = Vector((center.x, center.y, base_z + height * 0.52))
    elif bone_name == "abdomen":
        pos = Vector((center.x, center.y, base_z + height * 0.58))
    elif bone_name == "abdomen2":
        pos = Vector((center.x, center.y, base_z + height * 0.64))
    elif bone_name == "chest":
        pos = Vector((center.x, center.y, base_z + height * 0.70))
    elif bone_name == "neck":
        pos = Vector((center.x, center.y, base_z + height * 0.82))
    elif bone_name == "head":
        pos = Vector((center.x, center.y, base_z + height * 0.88))
    
    # Left leg
    elif bone_name == "lThigh":
        pos = Vector((center.x + width * 0.15, center.y - depth * 0.1, base_z + height * 0.50))
    elif bone_name == "lShin":
        pos = Vector((center.x + width * 0.15, center.y - depth * 0.05, base_z + height * 0.26))
    elif bone_name == "lFoot":
        pos = Vector((center.x + width * 0.15, center.y - depth * 0.05, base_z + height * 0.05))
    elif bone_name == "lToe":
        pos = Vector((center.x + width * 0.15, center.y + depth * 0.15, base_z + height * 0.02))
    elif bone_name in ["lBigToe", "lSmallToe1"]:
        pos = Vector((center.x + width * 0.15, center.y + depth * 0.20, base_z + height * 0.01))
    elif bone_name == "lSmallToe2":
        pos = Vector((center.x + width * 0.13, center.y + depth * 0.21, base_z + height * 0.01))
    elif bone_name == "lSmallToe3":
        pos = Vector((center.x + width * 0.11, center.y + depth * 0.21, base_z + height * 0.01))
    elif bone_name == "lSmallToe4":
        pos = Vector((center.x + width * 0.09, center.y + depth * 0.20, base_z + height * 0.01))
    
    # Right leg
    elif bone_name == "rThigh":
        pos = Vector((center.x - width * 0.15, center.y - depth * 0.1, base_z + height * 0.50))
    elif bone_name == "rShin":
        pos = Vector((center.x - width * 0.15, center.y - depth * 0.05, base_z + height * 0.26))
    elif bone_name == "rFoot":
        pos = Vector((center.x - width * 0.15, center.y - depth * 0.05, base_z + height * 0.05))
    elif bone_name == "rToe":
        pos = Vector((center.x - width * 0.15, center.y + depth * 0.15, base_z + height * 0.02))
    elif bone_name in ["rBigToe", "rSmallToe1"]:
        pos = Vector((center.x - width * 0.15, center.y + depth * 0.20, base_z + height * 0.01))
    elif bone_name == "rSmallToe2":
        pos = Vector((center.x - width * 0.13, center.y + depth * 0.21, base_z + height * 0.01))
    elif bone_name == "rSmallToe3":
        pos = Vector((center.x - width * 0.11, center.y + depth * 0.21, base_z + height * 0.01))
    elif bone_name == "rSmallToe4":
        pos = Vector((center.x - width * 0.09, center.y + depth * 0.20, base_z + height * 0.01))
    
    # Left arm
    elif bone_name == "lCollar":
        pos = Vector((center.x + width * 0.12, center.y, base_z + height * 0.75))
    elif bone_name == "lShldr":
        pos = Vector((center.x + width * 0.25, center.y, base_z + height * 0.75))
    elif bone_name == "lForeArm":
        pos = Vector((center.x + width * 0.35, center.y, base_z + height * 0.60))
    elif bone_name == "lHand":
        pos = Vector((center.x + width * 0.45, center.y, base_z + height * 0.50))
    elif bone_name in ["lThumb1", "lThumb2"]:
        pos = Vector((center.x + width * 0.45, center.y - depth * 0.05, base_z + height * 0.50))
    elif bone_name in ["lCarpal1", "lIndex1", "lIndex2", "lIndex3", "lMid1", "lMid2", "lMid3"]:
        pos = Vector((center.x + width * 0.48, center.y, base_z + height * 0.50))
    elif bone_name in ["lCarpal2", "lRing1", "lRing2", "lRing3", "lPinky1", "lPinky2", "lPinky3"]:
        pos = Vector((center.x + width * 0.48, center.y + depth * 0.03, base_z + height * 0.50))
    
    # Right arm
    elif bone_name == "rCollar":
        pos = Vector((center.x - width * 0.12, center.y, base_z + height * 0.75))
    elif bone_name == "rShldr":
        pos = Vector((center.x - width * 0.25, center.y, base_z + height * 0.75))
    elif bone_name == "rForeArm":
        pos = Vector((center.x - width * 0.35, center.y, base_z + height * 0.60))
    elif bone_name == "rHand":
        pos = Vector((center.x - width * 0.45, center.y, base_z + height * 0.50))
    elif bone_name in ["rThumb1", "rThumb2"]:
        pos = Vector((center.x - width * 0.45, center.y - depth * 0.05, base_z + height * 0.50))
    elif bone_name in ["rCarpal1", "rIndex1", "rIndex2", "rIndex3", "rMid1", "rMid2", "rMid3"]:
        pos = Vector((center.x - width * 0.48, center.y, base_z + height * 0.50))
    elif bone_name in ["rCarpal2", "rRing1", "rRing2", "rRing3", "rPinky1", "rPinky2", "rPinky3"]:
        pos = Vector((center.x - width * 0.48, center.y + depth * 0.03, base_z + height * 0.50))
    
    # Head and face
    elif bone_name == "lEye":
        pos = Vector((center.x + width * 0.03, center.y - depth * 0.15, base_z + height * 0.92))
    elif bone_name == "rEye":
        pos = Vector((center.x - width * 0.03, center.y - depth * 0.15, base_z + height * 0.92))
    elif bone_name == "upperJaw":
        pos = Vector((center.x, center.y - depth * 0.12, base_z + height * 0.85))
    elif bone_name == "lowerJaw":
        pos = Vector((center.x, center.y - depth * 0.12, base_z + height * 0.82))
    elif bone_name == "tongueBase":
        pos = Vector((center.x, center.y - depth * 0.10, base_z + height * 0.83))
    elif bone_name in ["tongue01", "tongue02", "tongue03", "tongue04", "tongue05", "tongueTip"]:
        pos = Vector((center.x, center.y - depth * 0.08, base_z + height * 0.83))
    
    # Additional
    elif bone_name == "lPectoral":
        pos = Vector((center.x + width * 0.08, center.y - depth * 0.08, base_z + height * 0.72))
    elif bone_name == "rPectoral":
        pos = Vector((center.x - width * 0.08, center.y - depth * 0.08, base_z + height * 0.72))
    
    else:
        pos = center
    
    return pos


def get_bone_length(bone_name, height):
    """Get bone length based on character height"""
    ratio = BONE_LENGTHS.get(bone_name, 0.05)
    return height * ratio


def create_skeleton(target_mesh, scale_factor):
    """Create new armature with Genesis 2 bone structure"""
    # Create new armature
    armature_data = bpy.data.armatures.new(name="Target_OBJ_Rig")
    armature_obj = bpy.data.objects.new("Target_OBJ_Rig", armature_data)
    
    # Link to scene
    bpy.context.collection.objects.link(armature_obj)
    
    # Set location to target mesh location
    armature_obj.location = target_mesh.location
    armature_obj.rotation_euler = target_mesh.rotation_euler
    
    # Switch to edit mode
    bpy.context.view_layer.objects.active = armature_obj
    bpy.ops.object.mode_set(mode='EDIT')
    
    edit_bones = armature_data.edit_bones
    created_bones = {}
    
    # Calculate target height for bone lengths
    target_height = get_mesh_height(target_mesh)
    
    # Create bones in order (parents first)
    bone_order = []
    
    # Build ordered list ensuring parents are created before children
    def add_bone_ordered(bone_name, order_list):
        if bone_name in order_list:
            return
        parent = GENESIS2_BONES[bone_name]["parent"]
        if parent and parent not in order_list:
            add_bone_ordered(parent, order_list)
        order_list.append(bone_name)
    
    for bone_name in GENESIS2_BONES:
        add_bone_ordered(bone_name, bone_order)
    
    # Create each bone
    for bone_name in bone_order:
        bone_data = GENESIS2_BONES[bone_name]
        parent_name = bone_data["parent"]
        
        # Create edit bone
        edit_bone = edit_bones.new(bone_name)
        
        # Calculate position
        head_pos = get_bone_position(bone_name, target_mesh, scale_factor)
        
        # Calculate tail position (direction based on bone type)
        bone_length = get_bone_length(bone_name, target_height)
        
        # Determine bone direction
        if bone_name in ["hip", "pelvis", "abdomen", "abdomen2", "chest", "neck", "head",
                         "lThigh", "rThigh", "lShin", "rShin", "lToe", "rToe",
                         "lCollar", "rCollar", "lShldr", "rShldr", "lForeArm", "rForeArm"]:
            tail_pos = head_pos + Vector((0, 0, bone_length))
        elif bone_name in ["lFoot", "rFoot"]:
            tail_pos = head_pos + Vector((0, bone_length, 0))
        elif bone_name in ["lHand", "rHand"]:
            tail_pos = head_pos + Vector((bone_length * 0.5, 0, 0))
        elif "l" in bone_name and any(x in bone_name for x in ["Thumb", "Index", "Mid", "Ring", "Pinky", "Toe", "SmallToe", "Carpal"]):
            tail_pos = head_pos + Vector((bone_length, 0, 0))
        elif "r" in bone_name and any(x in bone_name for x in ["Thumb", "Index", "Mid", "Ring", "Pinky", "Toe", "SmallToe", "Carpal"]):
            tail_pos = head_pos + Vector((-bone_length, 0, 0))
        elif bone_name in ["lEye", "rEye"]:
            tail_pos = head_pos + Vector((0, -bone_length, 0))
        elif bone_name in ["upperJaw", "lowerJaw"]:
            tail_pos = head_pos + Vector((0, bone_length, 0))
        elif "tongue" in bone_name:
            tail_pos = head_pos + Vector((0, bone_length, 0))
        elif bone_name in ["lPectoral", "rPectoral"]:
            tail_pos = head_pos + Vector((0, 0, bone_length))
        else:
            tail_pos = head_pos + Vector((0, 0, bone_length))
        
        edit_bone.head = head_pos
        edit_bone.tail = tail_pos
        
        # Set parent
        if parent_name and parent_name in created_bones:
            edit_bone.parent = created_bones[parent_name]
            edit_bone.use_connect = False  # Don't connect to allow pose copying
        
        created_bones[bone_name] = edit_bone
    
    # Return to object mode
    bpy.ops.object.mode_set(mode='OBJECT')
    
    return armature_obj


def copy_pose(source_armature, target_armature):
    """Copy pose from source to target armature"""
    if source_armature is None or target_armature is None:
        return False
    
    # Select target armature
    bpy.context.view_layer.objects.active = target_armature
    target_armature.select_set(True)
    
    # Switch to pose mode
    bpy.ops.object.mode_set(mode='POSE')
    
    target_pose_bones = target_armature.pose.bones
    source_pose_bones = source_armature.pose.bones
    
    # Copy matrix_basis for each matching bone
    for bone_name in GENESIS2_BONES:
        if bone_name in target_pose_bones and bone_name in source_pose_bones:
            target_bone = target_pose_bones[bone_name]
            source_bone = source_pose_bones[bone_name]
            
            # Copy the local transform
            target_bone.matrix_basis = source_bone.matrix_basis.copy()
    
    # Return to object mode
    bpy.ops.object.mode_set(mode='OBJECT')
    
    return True


def transfer_weights(source_mesh, target_mesh, target_armature):
    """Transfer weights using Data Transfer modifier"""
    if source_mesh is None or target_mesh is None:
        return False
    
    # Create a temporary scaled copy of source mesh for accurate weight transfer
    source_copy = source_mesh.copy()
    source_copy.data = source_mesh.data.copy()
    source_copy.name = "Temp_Source_Copy"
    bpy.context.collection.objects.link(source_copy)
    
    # Scale source copy to match target size
    target_height = get_mesh_height(target_mesh)
    source_height = get_mesh_height(source_mesh)
    
    if source_height > 0 and target_height > 0:
        temp_scale = target_height / source_height
        source_copy.scale = (temp_scale, temp_scale, temp_scale)
        bpy.context.view_layer.update()
    
    # Select target mesh
    bpy.context.view_layer.objects.active = target_mesh
    target_mesh.select_set(True)
    
    # Add Data Transfer modifier
    modifier = target_mesh.modifiers.new(name="WeightTransfer", type='DATA_TRANSFER')
    modifier.use_object_transform = True
    modifier.object = source_copy
    
    # Configure data transfer settings
    modifier.use_vert_data = True
    modifier.vert_mapping = 'POLYINTERP_NEAREST'  # API 4.2 compatible
    
    # Set data types to transfer vertex groups
    modifier.data_types_verts = {'VERTEX_GROUPS'}
    
    # Apply modifier
    bpy.context.view_layer.update()
    
    try:
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    except RuntimeError as e:
        # Try alternative apply method
        bpy.ops.object.modifier_move_to_index(modifier=modifier.name, index=0)
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    
    # Clean up temporary copy
    bpy.data.objects.remove(source_copy, do_unlink=True)
    
    return True


def parent_mesh_to_armature(mesh_obj, armature_obj):
    """Parent mesh to armature with automatic weights"""
    if mesh_obj is None or armature_obj is None:
        return False
    
    # Select both objects
    bpy.ops.object.select_all(action='DESELECT')
    mesh_obj.select_set(True)
    armature_obj.select_set(True)
    bpy.context.view_layer.objects.active = armature_obj
    
    # Parent with automatic weights
    bpy.ops.object.parent_set(type='ARMATURE', keepTransform=True)
    
    return True


class GENESIS2_OT_auto_rig(Operator):
    """Auto-rig selected mesh with Genesis 2 skeleton"""
    bl_idname = "genesis2.auto_rig"
    bl_label = "Auto-Rig Selected Mesh"
    bl_description = "Create Genesis 2 rig and transfer weights to selected mesh"
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        try:
            # Step 1: Identify objects
            source_mesh, source_armature = find_genesis_source()
            
            # Get selected target mesh
            target_mesh = None
            for obj in context.selected_objects:
                if obj.type == 'MESH' and obj != source_mesh:
                    target_mesh = obj
                    break
            
            if target_mesh is None:
                self.report({'ERROR'}, "Please select a target mesh to rig")
                return {'CANCELLED'}
            
            if source_mesh is None:
                self.report({'ERROR'}, "Genesis 2 source mesh not found. Please import Genesis 2 FBX first.")
                return {'CANCELLED'}
            
            if source_armature is None:
                self.report({'WARNING'}, "Source armature not found. Pose alignment will be skipped.")
            
            self.report({'INFO'}, f"Source: {source_mesh.name}, Target: {target_mesh.name}")
            
            # Step 2: Calculate scale factor
            scale_factor = calculate_scale_factor(source_mesh, target_mesh)
            self.report({'INFO'}, f"Scale Factor: {scale_factor:.3f}")
            
            # Step 3: Create skeleton
            target_armature = create_skeleton(target_mesh, scale_factor)
            self.report({'INFO'}, f"Created skeleton: {target_armature.name}")
            
            # Step 4: Copy pose (if source armature exists)
            if source_armature:
                if copy_pose(source_armature, target_armature):
                    self.report({'INFO'}, "Pose aligned successfully")
                else:
                    self.report({'WARNING'}, "Failed to copy pose")
            
            # Step 5: Transfer weights
            if transfer_weights(source_mesh, target_mesh, target_armature):
                self.report({'INFO'}, "Weights transferred successfully")
            else:
                self.report({'ERROR'}, "Failed to transfer weights")
            
            # Step 6: Parent mesh to armature
            if parent_mesh_to_armature(target_mesh, target_armature):
                self.report({'INFO'}, "Mesh parented to armature")
            else:
                self.report({'ERROR'}, "Failed to parent mesh")
            
            self.report({'INFO'}, "Auto-rigging completed!")
            
            return {'FINISHED'}
            
        except Exception as e:
            self.report({'ERROR'}, f"Error: {str(e)}")
            import traceback
            traceback.print_exc()
            return {'CANCELLED'}


class GENESIS2_PT_main_panel(Panel):
    """Main panel for Genesis 2 Auto-Rigger"""
    bl_label = "Genesis 2 Auto-Rigger"
    bl_idname = "GENESIS2_PT_main_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Genesis 2 Rig"
    
    def draw(self, context):
        layout = self.layout
        
        # Instructions
        box = layout.box()
        box.label(text="Instructions:")
        box.label(text="1. Import Genesis 2 FBX")
        box.label(text="2. Select target OBJ mesh")
        box.label(text="3. Click Auto-Rig button")
        
        layout.separator()
        
        # Auto-Rig button
        row = layout.row()
        row.scale_y = 1.5
        row.operator(GENESIS2_OT_auto_rig.bl_idname, icon='ARMATURE_DATA')
        
        # Status info
        layout.separator()
        source_mesh, source_armature = find_genesis_source()
        
        box = layout.box()
        box.label(text="Status:", icon='INFO')
        
        if source_mesh:
            box.label(text=f"✓ Source Mesh: {source_mesh.name}", icon='CHECKMARK')
        else:
            box.label(text="✗ Source Mesh: Not Found", icon='ERROR')
        
        if source_armature:
            box.label(text=f"✓ Source Armature: {source_armature.name}", icon='CHECKMARK')
        else:
            box.label(text="✗ Source Armature: Not Found", icon='ERROR')
        
        # Check for selected target
        target_selected = False
        for obj in context.selected_objects:
            if obj.type == 'MESH' and obj != source_mesh:
                target_selected = True
                box.label(text=f"✓ Target: {obj.name}", icon='CHECKMARK')
                break
        
        if not target_selected:
            box.label(text="✗ Target: No mesh selected", icon='ERROR')


classes = (
    GENESIS2_OT_auto_rig,
    GENESIS2_PT_main_panel,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
