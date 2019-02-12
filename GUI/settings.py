# defining constants

button_background_color = [0, 1, 0, 1]
button_selected_color = [1, 0, 1, 1]
button_down_color = [1, 0, 0, 1]

import kivy
import GUI
import GUI.formatted_button


def apply(kivy_widget):
    if isinstance(kivy_widget, GUI.formatted_button.FormattedButton):
        kivy_widget.background_color = button_background_color
        kivy_widget.down_color = button_down_color
    if isinstance(kivy_widget, GUI.icon_button.IconButton):
        kivy_widget.background_color = button_background_color
        kivy_widget.on_press_color = button_down_color
    elif isinstance(kivy_widget, GUI.song_list_viewer.ListSongButton):
        kivy_widget.on_press_color = button_down_color
        kivy_widget.deselected_color = button_background_color
        kivy_widget.selected_color = button_selected_color
    elif isinstance(kivy_widget, GUI.song_grid_viewer.GridSongButton):
        kivy_widget.background_color = button_background_color
        kivy_widget.down_color = button_down_color
    for child in kivy_widget.children:
        apply(child)
