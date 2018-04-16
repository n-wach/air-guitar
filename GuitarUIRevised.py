from kivy.app import App
from kivy.uix.widget import Widget
from kivy.lang import Builder
from kivy.core.window import Window
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.graphics import *
from kivy.properties import *
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.core.audio import SoundLoader
from kivy.base import EventLoopBase
from kivy.event import EventDispatcher
from kivy.animation import Animation
from kivy.clock import Clock
from functools import partial #passing in parameters to clock callback,
import random, time

sm = ScreenManager()
Window.clearcolor = (.95, .95, .95, 1) #background white

#ignore this for now it doesn't work. This is supposed to play a song
class SongSelectionScene(Screen):
    pass

class AnimateScene(Screen):
    #beat_1 and triangle are of type ObjectProperty, which means they are of any object type, therefore they can be assigned to any object of any kind later in the code
    #in these cases, in the kivy code, beat_1 and triangle is assigned to be different labels in the kivy. See the kivy for more instructions
    beat_1 = ObjectProperty(None)
    triangle = ObjectProperty(None)
    toggle = ObjectProperty(None)

    #r, g, b are variables of type NumericProperty, which means they can later be assigned to any integer or float. Right now, they're originally all set to 0
    r = NumericProperty(0)
    g = NumericProperty(0)
    b = NumericProperty(0)

    JText = StringProperty(None)
    rgb = StringProperty()


      #JingleBells is a ClassAttribute, owned by the class itself and the same for all instances (like a static field in Java) so it needs to be accessed through the ClassName = AnimateScene
    animationState = False

    index = 0


    #
    # def __init__(self):
    #     pass
    def __init__(self, name, beats, bpm, pathToSong, **kwargs):
        self.name = name
        self.beats = beats
        self.bpm = bpm
        self.audioFile = SoundLoader.load(pathToSong)     #'/home/pi/Downloads/jingle_bells.mp3'
        super(Screen, self).__init__(**kwargs)

    def doNothing(self):
        pass

    def finish(self, dt):
        AnimateScene.animationState == False
        self.toggle.text = 'Start'


    def playJingleBells(self):
        self.animate()


    #the following access the width and height of the current screen using the width and height properties of the Window object. These methods are used in the Kivy and below in other Python methods for positioning
    def getWindowWidth(self):
        return Window.width

    def getWindowHeight(self):
        return Window.height

    def animation_complete(self):
        # AnimateScene.JingleBells.stop()
        self.toggle.text = 'Start'
        #for each variable r, g, b, assign it to a random float between 0.0 and 1.1, inclusive. r, g, and b will later be referenced in the kivy as color parameters for the triangle. So this method actually changes the color of the triangle each time an animation is complete (see below on_complete=animation_complete)
        self.r = random.uniform(0.0, 1.0)
        self.g = random.uniform(0.0, 1.0)
        self.b = random.uniform(0.0, 1.0)

    def runNextFrame(self, *args):
        if(self.index == 1):
            self.audioFile.play()
        #self.canvas.clear()
        #AnimateScene.rgb = [AnimateScene.r, AnimateScene.g, AnimateScene.b]
        print("DONE")
        self.r = random.uniform(0.0, 1.0)
        self.g = random.uniform(0.0, 1.0)
        self.b = random.uniform(0.0, 1.0)

        if(self.index < len(self.beats)):
            beatTime = 1/(self.bpm * self.beats[self.index])
            animation = Animation(x=self.getWindowWidth()/2, y=0, duration=beatTime)
            animation += Animation(size=(0, 0), duration=0.0)
            animation += Animation(x=self.getWindowWidth(), y=0, duration=0.0)
            animation += Animation(size=(10, self.getWindowHeight()), duration=0.0)

            animation.start(self.beat_1)
            print("start animation before sleep")
            #time.sleep(5)
            print("start animation after sleep")
            #self.runNextFrame()
            animation.bind(on_complete = self.runNextFrame)
            #Clock.schedule_once(self.runNextFrame, beatTime)

            self.index += 1


Builder.load_string("""
<SongSelectionScene>:
    name: 'song_selection'
    FloatLayout:
        size_hint: None, None  #Needed to be able to define define height and width of widgets
        Label:
            size_hint: None,None
            size: 100, 50
            center_x: root.center_x
            center_y: root.center_y / 8
            text: 'Song Selection'
        Button:  #to jingle bells scene
            size_hint: None,None
            text: 'Jingle Bells'
            font_size: 40
            size: 250, 60
            background_color: .1,.1,.1,1
            center: root.center_x, root.center_y
            on_release:
                root.manager.transition.direction = 'left'
                root.manager.current = 'jingleBells'
<AnimateScene>:
    #name = 'jingleBells'
    #assign the ObjectProperty beat_1 defined above in the Python to the id _beat_1, which belongs to the rectangular label a few lines down. You can do this because variables of type ObjectProperty can refer to any object
    beat_1: _beat_1
    #assign the ObjectProperty triangle defined above in the Python to the id _triangle, which belongs to the triangular label a few lines down
    triangle: _triangle
    toggle: _toggle
    FloatLayout:
        size_hint: None, None  #Needed to be able to define define height and width of widgets
        Label:
            #assign the id _beat_1 to this label
            id: _beat_1
            size_hint: None,None
            size: 10, root.getWindowHeight()
            center_x: root.center_x*2
            center_y: root.center_y
            #use canvas to "re-draw" the label as a solid rectangle, giving it color and fill which it wouldn't normally have
            canvas:
                #gives the label a red color
                Color:
                    rgba: 1,0,0,1
                #re-draws the label, custom, to be a rectangle of the size and position defined right above canvas. It does this b referencing the label's id, _beat_1, which you can think of being "a level above the canvas" (like how the canvas is another layer of definion because it's indented more, etc, so you can access _beat_1's properties directly from canvas without the id)
                Rectangle
                    pos: _beat_1.pos
                    size: _beat_1.size

        Button:
            id: _toggle
            text: 'Start'
            size: 50, 50
            center_x: root.center_x/5
            center_y: root.center_y/5
        #start the animation by pressing the button
            on_release: root.runNextFrame()
        Label:
            #assign the id _triangle to this label
            id: _triangle
            size_hint: None,None
            size: 50, 50
            center_x: root.center_x
            center_y: root.center_y
            #use canvas to "re-draw" the label as a solid triangle, giving it color and fill which it wouldn't normally have
            canvas:
                Color:
                #gives the label a color which is defined above using the variables r, g, and b in the uppermost, or "root," class. Recall that these variables are "NumericProperties" and can be set to any integer or float, just like how objects of type ObjectProperty can be set to any object of any type
                #r, g, and b are originally set to 0, 0, 0 (which you'll see above in the Python as each is set to NumbericProperty(0), which gives the triangle label an initial black color)
                #the reason this is done is so the color of the triangle can be changed dynamically, whenever the animation of the scrolling rectangles (as you'll see in the GUI) is complete
                #so once the rectangles disappear halfway across the page, where the triangle is placed, it's like the triangle changes color whenever it's hit by a rectangle
                    rgba: root.r, root.g, root.b, 1
                Triangle
                #re-draws the label, custom, to be a triangle. It draws the triangle by supplying the coordinates (x, y) of all 3 points of the triangle. It does this b referencing the label's id, _triangle.
                #the points are drawn referencing the window width and height, which are done through accessing the properties of the Window object. This is done above in the Python, in the methods getWindowWidth() and getWindowHeight() which are accessed here using root
                    points: [root.getWindowWidth() / 2 - root.getWindowWidth() / 10, 0, root.getWindowWidth() / 2 + root.getWindowWidth() / 10, 0, root.getWindowWidth() / 2 , root.getWindowHeight() / 10]
""")


'''build the UI'''
class GuitarUI(App):
    def build(self):
        return sm

'''add the scenes defined above to the UI and then run the UI'''
jingleBellsBeats = [1/60, 1/60, 1/120,
        1/60, 1/60, 1/120,
        1/60, 1/60, 1/60, 1/60, 1/120,
        1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/120,
        1/120]

jingleBellsPathToSong = 'jingle_bells.mp3'

sm.add_widget(SongSelectionScene(name='song_selection')) # adds MainScene to screenmanager
sm.add_widget(AnimateScene(name='jingleBells', beats = jingleBellsBeats, bpm = 120, pathToSong = jingleBellsPathToSong))




if __name__ == '__main__':
    GuitarUI().run()
