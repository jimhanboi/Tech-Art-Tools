# After executing script, a new tab named "3-point Lighting" will appear on the top menu bar
# Select your object and select the amount of light intensity you'd prefer in the "3-point Lighting" tab

import unreal
import os

# find this script's own folder and file name
SCRIPT_PATH = os.path.abspath(__file__)
FOLDER = os.path.dirname(SCRIPT_PATH)
MODULE = os.path.splitext(os.path.basename(SCRIPT_PATH))[0]

def create_lights(strength):
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    selected = actors.get_selected_level_actors()

    if not selected:
        unreal.log_warning("Please select an object in the level.")
        return

    center, extent = selected[0].get_actor_bounds(False)

    d = (extent.x + extent.y) * 2
    h = extent.z * 2

    # name, offset from center, intensity ratio
    lights = [
        ("Key_Light", unreal.Vector(d, d, h), 1.0),
        ("Fill_Light", unreal.Vector(d, -d, h * 0.2), 0.5),
        ("Back_Light", unreal.Vector(-d, d, h * 0.8), 0.2),
    ]

    with unreal.ScopedEditorTransaction("Create Lights"):
        for name, offset, ratio in lights:
            location = center + offset
            rotation = unreal.MathLibrary.find_look_at_rotation(location, center)

            light = actors.spawn_actor_from_class(unreal.RectLight, location, rotation)
            light.set_actor_label(name)
            light.set_folder_path("Light_Grp")

            distance = offset.length()
            comp = light.get_component_by_class(unreal.RectLightComponent)
            comp.set_mobility(unreal.ComponentMobility.MOVABLE)
            comp.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            comp.set_intensity(strength/2 * (distance / 100) ** 2 * ratio)
            comp.set_attenuation_radius(distance * 4)
            comp.set_source_width(d / 4)
            comp.set_source_height(d / 4)


def add_menu():
    menus = unreal.ToolMenus.get()
    main_menu = menus.find_menu("LevelEditor.MainMenu")
    menu = main_menu.add_sub_menu(main_menu.get_name(), "", "3-point Lighting", "3-point Lighting")

    for i in range(1, 11):
        entry = unreal.ToolMenuEntry(
            name=f"Strength{i}",
            type=unreal.MultiBlockType.MENU_ENTRY
        )
        entry.set_label(f"Light intensity: {i}")
        entry.set_string_command(
            unreal.ToolMenuStringCommandType.PYTHON,
            "",
            f"import sys, importlib; sys.path.append({FOLDER!r}); "
            f"importlib.import_module({MODULE!r}).create_lights({i})"
        )
        menu.add_menu_entry("", entry)

    menus.refresh_all_widgets()


# only build the menu when the file is run, not when a button imports it
if __name__ == "__main__":
    add_menu()