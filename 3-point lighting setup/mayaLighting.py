# Select an object first before running the code

import maya.cmds as cmds

obj = cmds.ls(selection=True)[0]
if not obj:
    cmds.warning("Please select at least one object.")

bbox = cmds.exactWorldBoundingBox(obj)

minX, minY, minZ, maxX, maxY, maxZ = bbox

width = maxX - minX
height = maxY - minY
depth = maxZ - minZ

centerX = (minX + maxX) / 2
centerY = (minY + maxY) / 2
centerZ = (minZ + maxZ) / 2

light_distance = width + depth

def askLightStrength():
    result = cmds.promptDialog(
        title="Light Strength",
        message="How strong you want your lighting to be (1-10): ",
        button=["OK", "Cancel"],
        defaultButton="OK",
        cancelButton="Cancel",
        dismissString="Cancel"
    )

    if result != "OK":
        return None

    text = cmds.promptDialog(query=True, text=True).strip()

    if text not in [str(n) for n in range(1, 11)]:
        cmds.warning("Please enter a whole number from 1 to 10.")
        return None

    return int(text)

intensity_scale = askLightStrength()
intensity = 5000*intensity_scale

def createLight(lightName):

    light_transform = cmds.createNode(
        "transform",
        name=lightName
    )

    light_shape = cmds.createNode(
        "areaLight",
        parent=light_transform,
        name=lightName + "Shape"
    )

    cmds.connectAttr(
        f"{light_transform}.instObjGroups[0]",
        "defaultLightSet.dagSetMembers",
        nextAvailable=True
    )

    return light_transform,light_shape

def lightAdjustment(light_transform, light_shape, values):
    # values = [x, y, z, intensity]
    cmds.setAttr(
        f"{light_transform}.translate",
        values[0],
        values[1],
        values[2],
        type="double3"
    )

    cmds.aimConstraint(
        obj,
        light_transform,
        aimVector=(0, 0, -1),
        upVector=(0, 1, 0),
        worldUpType="scene"
    )

    cmds.setAttr(f"{light_transform}.scale", 10, 10, 10, type="double3")
    cmds.setAttr(f"{light_shape}.intensity", values[3])

# name, X position, Y position, Z position, intensity
light_settings = [
    ("Key_Light",  centerX - light_distance, centerY + height,   centerZ + light_distance, intensity),
    ("Fill_Light", centerX + light_distance, centerY + height * 0.2, centerZ + light_distance, intensity / 2),
    ("Back_Light", centerX - light_distance, centerY + height * 0.8, centerZ - light_distance, intensity * 0.2),
]

all_lights = []

for name, x, y, z, light_intensity in light_settings:
    light_T, light_S = createLight(name)
    lightAdjustment(light_T, light_S, [x, y, z, light_intensity])
    all_lights.append(light_T)

light_group = cmds.group(all_lights, name="Light_Grp")