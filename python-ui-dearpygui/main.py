import dearpygui.dearpygui as dpg

dpg.create_context()

def button_callback(sender, app_data, user_data):
    current_value = dpg.get_value("display")
    if user_data == "=":
        try:
            result = str(eval(current_value))
            dpg.set_value("display", result)
        except Exception:
            dpg.set_value("display", "Error")
    elif user_data == "C":
        dpg.set_value("display", "")
    else:
        if current_value == "Error":
            current_value = ""
        dpg.set_value("display", current_value + user_data)

with dpg.window(label="Calculator", width=300, height=400, no_collapse=True, no_close=True):
    dpg.add_input_text(tag="display", default_value="", readonly=True, width=-1)
    
    buttons = [
        ['7', '8', '9', '/'],
        ['4', '5', '6', '*'],
        ['1', '2', '3', '-'],
        ['C', '0', '=', '+']
    ]
    
    for row in buttons:
        with dpg.group(horizontal=True):
            for btn in row:
                dpg.add_button(label=btn, width=65, height=60, user_data=btn, callback=button_callback)

dpg.create_viewport(title='DearPyGui Calculator', width=300, height=400)
dpg.setup_dearpygui()
dpg.show_viewport()
dpg.start_dearpygui()
dpg.destroy_context()
