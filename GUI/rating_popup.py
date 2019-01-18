from kivy.uix.modalview import ModalView

from GUI.icon_button import IconButton


class RatingPopup(ModalView):
    def __init__(self, **kwargs):
        super(RatingPopup, self).__init__(**kwargs)
        # for i in range(1, 5):
        #     self.rating_stars.add_widget(StarButton())


class StarButton(IconButton):
    def __init__(self, **kwargs):
        super(StarButton, self).__init__(**kwargs)