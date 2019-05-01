# defining constants

WILL_EMULATE = True

mode = "DPEA"

button_background_color = [1, 0, 0, 1]
button_selected_color = [1, 0, 0, 1]
button_down_color = [1, 1, 0, 1]
button_font_color = [1, 1, 1, 1]

menu_background_color = [0, 0, 1, 1]
menu_title_color = [0, 0, 0, 1]

music_player_background_color = [1, 1, 0, 1]
music_title_color = [0, 0, 0, 1]

rating_popup_background_color = [.2, .2, .2, 1]
rating_star_selected_color = [1, 1, 0, 1]
rating_star_deselected_color = [1, 1, 1, 1]
rating_star_down_color = [1, .7, .3, 1]

if mode == "T-Mobile":
    button_background_color = [.9176, .0392, .5569, 1]
    button_selected_color = [.2305, .3086, .9648, 1]
    button_down_color = [.2578, .6172, .9531, 1]
    button_font_color = [1, 1, 1, 1]

    music_player_background_color = [0, 0, 1, 1]
    menu_background_color = [0, 0, 0, 1]
    menu_title_color = [.9176, .0392, .5569, 1]

elif mode == "Superman":
    button_background_color = [1, 0, 0, 1]
    button_selected_color = [1, 0, 0, 1]
    button_down_color = [1, 1, 0, 1]
    button_font_color = [1, 1, 1, 1]

    menu_background_color = [0, 0, 1, 1]

    music_player_background_color = [1, 1, 0, 1]
    music_title_color = [0, 0, 0, 1]

elif mode == "DPEA":
    button_background_color = [1, 1, 1, 1]
    button_selected_color = [.9567, .7059, .1257, 1]
    button_down_color = [.9567, .7059, .1257, 1]
    button_font_color = [0, 0, 0, 1]

    music_player_background_color = [.9567, .7059, .1257, 1]
    menu_background_color = [0, 0, 0, 1]
    menu_title_color = [.9567, .7059, .1257, 1]

import kivy
from weakref import ref
import GUI
import GUI.formatted_button

monitored_widgets = []


def update_settings():
    for i, widget_ref in enumerate(monitored_widgets):
        if widget_ref() is not None:
            apply(widget_ref())
        else:
            monitored_widgets[i] = None


def apply(kivy_widget, monitor_widget=True):

    if monitor_widget and ref(kivy_widget) not in monitored_widgets:
        monitored_widgets.append(ref(kivy_widget))

    # applying settings to buttons
    if isinstance(kivy_widget, (GUI.formatted_button.FormattedButton, GUI.song_grid_viewer.GridSongButton)):
        kivy_widget.background_color = button_background_color
        kivy_widget.down_color = button_down_color
        kivy_widget.color = button_font_color
    elif isinstance(kivy_widget, GUI.icon_button.IconButton):
        kivy_widget.background_color = button_background_color
        kivy_widget.down_color = button_down_color
    elif isinstance(kivy_widget, GUI.song_list_viewer.ListSongButton):
        kivy_widget.color = button_font_color
        kivy_widget.on_press_color = button_down_color
        kivy_widget.deselected_color = button_background_color
        kivy_widget.selected_color = button_selected_color
    elif isinstance(kivy_widget, GUI.rating_popup.StarButton):
        kivy_widget.selected_color = rating_star_selected_color
        kivy_widget.deselected_color = rating_star_deselected_color
        kivy_widget.down_color = rating_star_down_color

    # applying settings to screens
    elif isinstance(kivy_widget, GUI.autonomous_music_player.AutonomousMusicPlayer):
        kivy_widget.background_color = music_player_background_color
        kivy_widget.song_title_label.color = music_title_color
    elif isinstance(kivy_widget, (GUI.limited_song_select_menu.LimitedSongSelectMenu,
                                  GUI.all_song_select_menu.AllSongSelectMenu)):
        kivy_widget.background_color = menu_background_color
        for child in kivy_widget.children:
            if isinstance(child, kivy.uix.label.Label):
                child.color = menu_title_color
    elif isinstance(kivy_widget, GUI.rating_popup.RatingPopup):
        kivy_widget.background_color = rating_popup_background_color

    for child in kivy_widget.children:
        apply(child, monitor_widget=False)
