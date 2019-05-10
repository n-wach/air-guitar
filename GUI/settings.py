import json
import random
import weakref

import kivy
from numpy.random.mtrand import choice

import GUI

with open("../MidiFiles/songs.json") as song_file:
    unsorted_songs = json.loads(song_file.read())
    songs = sorted(unsorted_songs, key=lambda kv: kv["title"])


jacks_secret_list_of_preferred_songs = ["LoveStory.mid", "EyeOfTheTiger.mid", "Snow.mid", "Despacito.mid",
                                        "JingleBellRock.mid", "CanonD.mid"]


def get_weighted_random_songs(song_list, num_randoms):
    try:
        with open("../MidiFiles/song_statistics.json") as song_file:
            song_statistics = json.loads(song_file.read())
    except (json.JSONDecodeError, FileNotFoundError):
        song_statistics = {}

    weight_list = []
    for song in song_list:
        try:
            stats = song_statistics[song["file_name"]]
            weight = (stats["num_plays"] + 1) * (stats["avg_rating"] + 1)
            weight_list.append(weight)
        except (KeyError, TypeError):
            # TypeError will happen if avg_rating is None
            weight_list.append(1)

    weight_sum = 0
    for w in weight_list:
        weight_sum += w
    weight_list = [w / weight_sum for w in weight_list]

    random_songs = choice(song_list, 4, p=weight_list, replace=False).tolist()

    add_jacks_song = True
    for song in random_songs:
        if song["file_name"] in jacks_secret_list_of_preferred_songs:
            add_jacks_song = False

    if add_jacks_song and random.randint(1, 100) <= 60:
        # add jack's song to "random" songs
        song_to_be_removed = random.choice(random_songs)
        random_songs.remove(song_to_be_removed)
        insert_index = random.randint(0, len(random_songs) - 1)
        title_of_song_to_be_added = random.choice(jacks_secret_list_of_preferred_songs)
        song_to_be_added = None
        for song in song_list:
            if song["file_name"] == title_of_song_to_be_added:
                song_to_be_added = song
        if song_to_be_added:
            random_songs.insert(insert_index, song_to_be_added)
        else:
            random_songs.insert(insert_index, song_to_be_removed)

    return random_songs


WILL_EMULATE = False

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


monitored_widgets = []


def update_settings():
    for i, widget_ref in enumerate(monitored_widgets):
        if widget_ref() is not None:
            apply(widget_ref())
        else:
            monitored_widgets[i] = None


def apply(kivy_widget, monitor_widget=True):
    if monitor_widget and weakref.ref(kivy_widget) not in monitored_widgets:
        monitored_widgets.append(weakref.ref(kivy_widget))

    # applying settings to buttons
    if isinstance(kivy_widget, (GUI.formatted_button.FormattedButton, GUI.best_songs_screen.GridSongButton)):
        kivy_widget.background_color = button_background_color
        kivy_widget.down_color = button_down_color
        kivy_widget.color = button_font_color
    elif isinstance(kivy_widget, GUI.icon_button.IconButton):
        kivy_widget.background_color = button_background_color
        kivy_widget.down_color = button_down_color
    elif isinstance(kivy_widget, GUI.all_songs_screen.ListSongButton):
        kivy_widget.color = button_font_color
        kivy_widget.selected_color = button_selected_color
    elif isinstance(kivy_widget, GUI.rating_popup.StarButton):
        kivy_widget.selected_color = rating_star_selected_color
        kivy_widget.deselected_color = rating_star_deselected_color
        kivy_widget.down_color = rating_star_down_color

    # applying settings to screens
    elif isinstance(kivy_widget, GUI.play_screen.PlayScreen):
        kivy_widget.background_color = music_player_background_color
        kivy_widget.song_title_label.color = music_title_color
    elif isinstance(kivy_widget, (GUI.best_songs_screen.BestSongsScreen,
                                  GUI.all_songs_screen.AllSongsScreen)):
        kivy_widget.background_color = menu_background_color
        for child in kivy_widget.children:
            if isinstance(child, kivy.uix.label.Label):
                child.color = menu_title_color
    elif isinstance(kivy_widget, GUI.rating_popup.RatingPopup):
        kivy_widget.background_color = rating_popup_background_color

    for child in kivy_widget.children:
        apply(child, monitor_widget=False)



