import maya.cmds as cmds

def process_materials(
    obj, mat_type, color=None, prefix="", suffix="", start=1,
    unique=False, assign_if_none=False
):
    """
    จัดการสร้าง / assign / rename material ตามค่าที่ส่งมา

    obj            : ชื่อ object
    mat_type       : ชนิด material ("Lambert", "Blinn", "Standard Surface")
    color          : [R, G, B] 0-1 หรือ None
    prefix, suffix : string
    start          : เลขเริ่มต้น
    unique         : ถ้า True ให้สร้าง material ใหม่สำหรับ object นี้
    assign_if_none : ถ้า True ให้ assign material เฉพาะ object ที่ไม่มี material
    """
    results = []
    count = start

    # หา material ปัจจุบันของ object
    shading_groups = cmds.listConnections(obj, type='shadingEngine') or []
    mats = []
    for sg in shading_groups:
        mats += cmds.ls(cmds.listConnections(sg + ".surfaceShader"), materials=True) or []

    # 1. ถ้า object ไม่มี material และ assign_if_none ถูกเลือก
    if not mats and assign_if_none:
        mat = create_material(mat_type)
        assign_material(obj, mat)
        if color:
            if cmds.objExists(mat + ".color"):
                cmds.setAttr(mat + ".color", *color, type="double3")

        new_name = "_".join([p for p in [prefix, mat, str(count), suffix] if p])
        new_mat = cmds.rename(mat, new_name)
        results.append(("NoMat_Assign", new_mat))
        count += 1
        mats = [new_mat]  # อัปเดตรายชื่อ material

    # 2. ถ้า unique ถูกเลือก → สร้าง material ใหม่เฉพาะ object
    if unique:
        new_mat = create_material(mat_type)
        assign_material(obj, new_mat)
        if color:
            if cmds.objExists(new_mat + ".color"):
                cmds.setAttr(new_mat + ".color", *color, type="double3")
        new_name = "_".join([p for p in [prefix, new_mat, str(count), suffix] if p])
        new_mat = cmds.rename(new_mat, new_name)
        results.append(("Unique", new_mat))
        count += 1
        # ไม่ return ทันที → ยังสามารถ handle rename ของ mats เดิมต่อได้

    # 3. ถ้าไม่ unique → rename material เดิม และ set สีถ้ามี
    if mats and not unique:
        for mat in mats:
            new_name = "_".join([p for p in [prefix, mat, str(count), suffix] if p])
            if cmds.objExists(new_name):
                continue
            new_mat = cmds.rename(mat, new_name)
            if color:
                if cmds.objExists(new_mat + ".color"):
                    cmds.setAttr(new_mat + ".color", *color, type="double3")
            assign_material(obj, new_mat)
            results.append(("Normal", new_mat))
            count += 1

    return results


def create_material(mat_type):
    """สร้าง material ตามชนิดที่เลือก"""
    if mat_type.lower() == "lambert":
        return cmds.shadingNode("lambert", asShader=True)
    elif mat_type.lower() == "blinn":
        return cmds.shadingNode("blinn", asShader=True)
    else:
        return cmds.shadingNode("standardSurface", asShader=True)


def assign_material(obj, mat):
    """เชื่อม material กับ object"""
    sg = mat + "SG"
    if not cmds.objExists(sg):
        sg = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name=sg)
        cmds.connectAttr(mat + ".outColor", sg + ".surfaceShader", force=True)
    cmds.sets(obj, edit=True, forceElement=sg)
