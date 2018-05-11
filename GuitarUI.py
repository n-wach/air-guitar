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
from datetime import datetime
from functools import partial #passing in parameters to clock callback,
import random, time, threading, os#, Slush
#import Manager


sm = ScreenManager()
Window.clearcolor = (.95, .95, .95, 1) #background white



#b = Slush.sBoard()
#tabMotor = Slush.Motor(0)

# tabMotor.resetDev()
#
# tabMotor.setCurrent(20, 20, 20, 20)
#
# tabMotor.setAccel(2000)
# tabMotor.setDecel(2000)
# tabMotor.setMaxSpeed(1500)


##############Home the stepper:#####################3





#ignore this for now it doesn't work. This is supposed to play a song
class SongSelectionScene(Screen):
    def getWindowWidth(self):
        return Window.width

    def getWindowHeight(self):
        return Window.height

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


    E1g = NumericProperty(0)
    A2g = NumericProperty(0)
    D3g = NumericProperty(0)
    G4g = NumericProperty(0)
    B5g = NumericProperty(0)
    E6g = NumericProperty(0)

    E1text = StringProperty('')
    A2text = StringProperty('')
    D3text = StringProperty('')
    G4text = StringProperty('')
    B5text = StringProperty('')
    E6text = StringProperty('')

    textArray = ['', '', '', '', '', '']
    colorArray = [0, 0, 0, 0, 0, 0]

    animationState = False
    start_time = 0
    index = 0
    pathSize = 0
    tupleNum = 0

    tabMotorpos = 0

    tabPos1 = 1
    tabPos2 = 2


    fileName = ""


    def __init__(self, name, beats, bpm, pathToSong, fileName, **kwargs):
        ###home the stepper
        #tabMotor.goHome()

        self.name = name
        self.beats = beats
        self.bpm = bpm
        #self.manager = Manager.Manager()
        #self.manager.start()
        #self.manager.set_event('event defined in arduino')
        #self.manager.set_state('state defined in arduino')
        self.pathToSong = pathToSong
        self.fileName = pathToSong
        self.audioFile = SoundLoader.load(pathToSong)
        self.pathSize = os.path.getsize(self.pathToSong)
        super(Screen, self).__init__(**kwargs)

    def doNothing(self, *args):
        pass

    def playJingleBells(self):
        self.animate()

    def tabMotorToPos1(self):
        self.tabMotorPos = 1
        pass#tabMotor.goTo(self.tabPos1)


    def tabMotorToPos2(self):
        self.tabMotorPos = 2
        pass#tabMotor.goTo(self.tabPos2)



    #the following access the width and height of the current screen using the width and height properties of the Window object. These methods are used in the Kivy and below in other Python methods for positioning
    def getWindowWidth(self):
        return Window.width

    def getWindowHeight(self):
        return Window.height

    def start(self):
        if(self.index >= len(self.beats) or self.animationState == False):
            self.index = 0
            if(self.name == "teenSpirit"):
                self.tabMotorToPos2()
                print("tab to pos 2")
            self.runNextFrame()

    # def loadFile(self, filename):
    #     with codecs.open(filename, 'rb',  'utf-8') as f:
    #         return f.readlines()

    # def loadFileTime(self):
    #     start_time = time.time()
    #     temp = SoundLoader.load(self.pathToSong)
    #     return time.time() - start_time

    def playSound(self, *args):
        self.audioFile.play()

    def runNextFrame(self, *args):
        self.animationState = True
        if(self.index == 0):
            t = threading.Timer(self.pathSize * 0.0000009, self.playSound)
            t.start()
        if(self.index >= len(self.beats)):
            self.animationState = False
        self.r = random.uniform(0.0, 1.0)
        self.g = random.uniform(0.0, 1.0)
        self.b = random.uniform(0.0, 1.0)

        if(self.tupleNum < len(self.beats)):
            tuple = self.beats[self.tupleNum]
            if(tuple[2] != self.tabMotorPos):
                if(tuple[2] == 1):
                    self.tabMotorToPos1()
                    print('tab to pos 1')
                elif(tuple[2] == 2):
                    self.tabMotorToPos2()
                    print('tab to pos 2')

            for i in range(0, len(tuple[1])):
                if(tuple[1][i] >= 0):
                    self.colorArray[i] = 1
                    self.textArray[i] = str(tuple[1][i])
                else:
                    self.colorArray[i] = 0
                    self.textArray[i] = ''
                    #print(StringProperty(tuple))



        self.E1g = self.colorArray[0]
        self.A2g = self.colorArray[1]
        self.D3g = self.colorArray[2]
        self.G4g = self.colorArray[3]
        self.B5g = self.colorArray[4]
        self.E6g = self.colorArray[5]

        self.E1text = self.textArray[0]
        self.A2text = self.textArray[1]
        self.D3text = self.textArray[2]
        self.G4text = self.textArray[3]
        self.B5text = self.textArray[4]
        self.E6text = self.textArray[5]

        if(self.index < len(self.beats)):
            self.beatTime = 1/(self.bpm * self.beats[self.index][0])
            self.animation = Animation(x=self.getWindowWidth()/2, y=0, duration=self.beatTime)
            self.animation += Animation(size=(0, 0), duration=0.0)
            self.animation += Animation(x=self.getWindowWidth(), y=0, duration=0.0)
            self.animation += Animation(size=(10, self.getWindowHeight()), duration=0.0)
            #print(self.beatTime)
            self.animation.start(self.beat_1)
            self.animation.bind(on_complete = self.runNextFrame)

            self.index += 1
            self.tupleNum += 1


    def stopSong(self):
        if(self.animationState == True or self.audioFile.state == 'play'):
            self.animation.cancel(self.beat_1)
            self.animationState = False
            self.audioFile.stop()



Builder.load_string("""
<SongSelectionScene>:
    name: 'song_selection'
    FloatLayout:
        size_hint: None, None  #Needed to be able to define define height and width of widgets
        Label:
            id: selection
            size_hint: None,None
            size: 400, 100
            center_x: root.center_x
            center_y: root.center_y * 1.8
            font_size: 75
            text: 'Song Selection'
            color: 0.5, 0, 1, 1

        Button:  #to jingle bells scene
            size_hint: None,None
            text: 'Incubus Drive'
            font_size: 40
            size: 250, 60
            background_color: 0.5, 0.95, 0, 1
            center: root.center_x, root.center_y * (4/3)
            on_release:
                root.manager.transition.direction = 'left'
                root.manager.current = 'incubusDrive'

        Button:  #to twinkle twinkle little star scene
            size_hint: None,None
            text: 'Use Somebody'
            font_size: 40
            size: 500, 60
            background_color: 0.4, 0, 0.5, 0.8
            center: root.center_x, root.center_y / 1.5
            on_release:
                root.manager.transition.direction = 'left'
                root.manager.current = 'useSomebody'

        Button:  #to we wish you a merry christmas scene
            size_hint: None,None
            text: 'Smells Like Teen Spirit'
            font_size: 40
            size: 650, 60
            background_color: 1, 0, 0.8, 1
            center: root.center_x, root.center_y / 3
            on_release:
                root.manager.transition.direction = 'left'
                root.manager.current = 'teenSpirit'

        Button:  #to greensleves scene
            size_hint: None,None
            text: 'Greensleeves'
            font_size: 40
            size: 250, 60
            background_color: 0, 1, 0, 0.6
            center: root.center_x, root.center_y
            on_release:
                root.manager.transition.direction = 'left'
                root.manager.current = 'greensleeves'

<AnimateScene>:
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
                    rgba: 0,0.5,0.75,1
                #re-draws the label, custom, to be a rectangle of the size and position defined right above canvas. It does this b referencing the label's id, _beat_1, which you can think of being "a level above the canvas" (like how the canvas is another layer of definion because it's indented more, etc, so you can access _beat_1's properties directly from canvas without the id)
                Rectangle
                    pos: _beat_1.pos
                    size: _beat_1.size
        Label:
            #assign the id _beat_1 to this label
            id: _E1
            size_hint: None,None
            size: 200, 3
            center_x: root.center_x / 2
            center_y: 3 * root.center_y / 7 + root.center_y / 2
            #use canvas to "re-draw" the label as a solid rectangle, giving it color and fill which it wouldn't normally have
            canvas:
                Color:
                    rgba: 0, root.E1g, 0, 1
                #re-draws the label, custom, to be a rectangle of the size and position defined right above canvas. It does this b referencing the label's id, _beat_1, which you can think of being "a level above the canvas" (like how the canvas is another layer of definion because it's indented more, etc, so you can access _beat_1's properties directly from canvas without the id)
                Rectangle
                    pos: _E1.pos
                    size: _E1.size
        Label:
            #assign the id _beat_1 to this label
            id: _A2
            size_hint: None,None
            size: 200, 3
            center_x: root.center_x / 2
            center_y: 4 * root.center_y / 7 + root.center_y / 2
            #use canvas to "re-draw" the label as a solid rectangle, giving it color and fill which it wouldn't normally have
            canvas:
                Color:
                    rgba: 0, root.A2g, 0, 1
                #re-draws the label, custom, to be a rectangle of the size and position defined right above canvas. It does this b referencing the label's id, _beat_1, which you can think of being "a level above the canvas" (like how the canvas is another layer of definion because it's indented more, etc, so you can access _beat_1's properties directly from canvas without the id)
                Rectangle
                    pos: _A2.pos
                    size: _A2.size

        Label:
            #assign the id _beat_1 to this label
            id: _D3
            size_hint: None,None
            size: 200, 3
            center_x: root.center_x / 2
            center_y: 5 * root.center_y / 7  + root.center_y / 2
            #use canvas to "re-draw" the label as a solid rectangle, giving it color and fill which it wouldn't normally have
            canvas:
                Color:
                    rgba: 0, root.D3g, 0, 1
                Rectangle
                    pos: _D3.pos
                    size: _D3.size

        Label:
            #assign the id _beat_1 to this label
            id: _G4
            size_hint: None,None
            size: 200, 3
            center_x: root.center_x / 2
            center_y: 6 * root.center_y / 7  + root.center_y / 2
            #use canvas to "re-draw" the label as a solid rectangle, giving it color and fill which it wouldn't normally have
            canvas:
                Color:
                    rgba: 0, root.G4g, 0, 1
                Rectangle
                    pos: _G4.pos
                    size: _G4.size

        Label:
            #assign the id _beat_1 to this label
            id: _B5
            size_hint: None,None
            size: 200, 3
            center_x: root.center_x / 2
            center_y: 7 * root.center_y / 7  + root.center_y / 2
            #use canvas to "re-draw" the label as a solid rectangle, giving it color and fill which it wouldn't normally have
            canvas:
                Color:
                    rgba: 0, root.B5g, 0, 1
                Rectangle
                    pos: _B5.pos
                    size: _B5.size

        Label:
            id: _E6
            size_hint: None,None
            size: 200, 3
            center_x: root.center_x / 2
            center_y: 8 * root.center_y / 7 + root.center_y / 2
            #use canvas to "re-draw" the label as a solid rectangle, giving it color and fill which it wouldn't normally have
            canvas:
                Color:
                    rgba: 0, root.E6g, 0, 1
                Rectangle
                    pos: _E6.pos
                    size: _E6.size

        Label:
            size_hint: None,None
            size: 50, 50
            text: 'E'
            color: 0, 0, 0, 1
            font_size: 25
            center_x: root.center_x / 4.4
            center_y: 3 * root.center_y / 7 + root.center_y / 2
        Label:
            size_hint: None,None
            size: 50, 50
            text: 'A'
            color: 0, 0, 0, 1
            font_size: 25
            center_x: root.center_x / 4.4
            center_y: 4 * root.center_y / 7 + root.center_y / 2
        Label:
            size_hint: None,None
            size: 50, 50
            text: 'D'
            color: 0, 0, 0, 1
            font_size: 25
            center_x: root.center_x / 4.4
            center_y: 5 * root.center_y / 7 + root.center_y / 2
        Label:
            size_hint: None,None
            size: 50, 50
            text: 'G'
            color: 0, 0, 0, 1
            font_size: 25
            center_x: root.center_x / 4.4
            center_y: 6 * root.center_y / 7 + root.center_y / 2
        Label:
            size_hint: None,None
            size: 50, 50
            text: 'B'
            color: 0, 0, 0, 1
            font_size: 25
            center_x: root.center_x / 4.4
            center_y: 7 * root.center_y / 7 + root.center_y / 2
        Label:
            size_hint: None,None
            size: 50, 50
            text: 'E'
            color: 0, 0, 0, 1
            font_size: 25
            center_x: root.center_x / 4.4
            center_y: 8 * root.center_y / 7 + root.center_y / 2





        Label:
            id: _E1text
            size_hint: None,None
            size: 50, 50
            text: root.E1text
            color: 0, 0, 0, 1
            font_size: 25
            center_x: root.center_x / 2
            center_y: 3 * root.center_y / 7 + root.center_y / 2

        Label:
            id: _A2text
            size_hint: None,None
            size: 50, 50
            text: root.A2text
            color: 0, 0, 0, 1
            font_size: 25
            center_x: root.center_x / 2
            center_y: 4 * root.center_y / 7 + root.center_y / 2
        Label:
            id: _D3text
            size_hint: None,None
            size: 50, 50
            text: root.D3text
            color: 0, 0, 0, 1
            font_size: 25
            center_x: root.center_x / 2
            center_y: 5 * root.center_y / 7 + root.center_y / 2
        Label:
            id: _G4text
            size_hint: None,None
            size: 50, 50
            text: root.G4text
            color: 0, 0, 0, 1
            font_size: 25
            center_x: root.center_x / 2
            center_y: 6 * root.center_y / 7 + root.center_y / 2
        Label:
            id: _B5text
            size_hint: None,None
            size: 50, 50
            text: root.B5text
            color: 0, 0, 0, 1
            font_size: 25
            center_x: root.center_x / 2
            center_y: 7 * root.center_y / 7 + root.center_y / 2
        Label:
            id: _E6text
            size_hint: None,None
            size: 50, 50
            text: root.E6text
            color: 0, 0, 0, 1
            font_size: 25
            center_x: root.center_x / 2
            center_y: 8 * root.center_y / 7 + root.center_y / 2


        Label:
            id: tabBars
            size_hint: None,None
            size: 3, 5 * root.center_y / 7
            center_x: root.center_x
            center_y: root.center_y
            #use canvas to "re-draw" the label as a solid rectangle, giving it color and fill which it wouldn't normally have
            canvas:
                Color:
                    rgba: 0, 0, 0, 1
                Rectangle
                    pos: root.center_x / 2 - 100, 3 * root.center_y / 7 + root.center_y / 2
                    size: tabBars.size
                Rectangle
                    pos: root.center_x / 2 + 100, 3 * root.center_y / 7 + root.center_y / 2
                    size: tabBars.size

        Button:
            id: _toggle
            text: 'Start'
            font_size: 40
            size: root.getWindowWidth()/20, root.getWindowWidth()/40
            center_x: root.center_x/5
            center_y: root.center_y/5
            background_color: 0, 0, 0, 1
        #start the animation by pressing the button
            on_release: root.start()

        Button:
            text: 'Exit'
            font_size: 40
            size: root.getWindowWidth()/20, root.getWindowWidth()/40
            center_x: root.center_x/5
            center_y: root.center_y/1.5
            background_color: 0, 0, 0, 1
        #start the animation by pressing the button
            on_release:
                root.stopSong()
                root.manager.transition.direction = 'right'
                root.manager.current = 'song_selection'

        Label:
            #assign the id _triangle to this label
            id: _triangle
            size_hint: None,None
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
#chords for hardware
#[# of pistons to pass in earlier rows + nth piston in that row (based on the string, 1-6 from low to high E)]
F = [0 + 1, 12 + 2, 12 + 3, 0, 0, 0] #stepper position 1
Bb = [0, 0 + 2, 12 + 3, 12 + 4, 0, 0]#stepper position 1
DA5 = [0, 0 + 0, 0 + 0, 0, 0, 0] #perfect 5th, stepper position 1
Ab = [0 + 1, 12 + 2, 12 + 3, 0, 0, 0]   # start at stepper second position (so everything moves 3 frets up), in reality [18 + 1, 30 + 2, 30, + 3, 0, 0, 0]
Db = [0, 0 + 2, 12 + 3, 12 + 4, 0, 0]#stepper position 2, in reality is [0, 18 + 2, 30 + 3, 30 + 4, 0, 0]

#simple chords for softwre -- what should light up
placeHolder = [-1, -1, -1, -1, -1, -1]
uF = [1, 3, 3, -1, -1, -1] #stepper position 1
uBb = [-1, 1, 3, 3, -1, -1]#stepper position 1
uD5 = [-1, 0, 0, -1, -1, -1] #perfect 5th, stepper position 1
uAb = [4, 6, 6, -1, -1, -1]   # start at stepper second position (so everything moves 3 frets up), in reality [18 + 1, 30 + 2, 30, + 3, 0, 0, 0]
uDb = [-1, 4, 6, 6, -1, -1]#stepper position 2, in reality is [0, 18 + 2, 30 + 3, 30 + 4, 0, 0]
uC = [-1, 3, 2, -1, 1, -1]
ue = [-1, 2, 2, -1, -1, -1]
ua = [-1, -1, 2, 2, 1, -1]
ue7 = [-1, 2, -1, -1, -1, -1]
uC7 = [-1, 3, 2, -1, -1, -1]
uA7 = [-1, -1, 2, -1, 2, -1]
uCsing = [-1, -1, -1, 5, -1, -1]
uFsing = [-1, -1, -1, -1, 6, -1]


#(beatLength, tonality chord array, tab stepper position)

teenSpiritBeats = [(1/60, placeHolder, 2),  #4:06
        (1/60, uCsing, 2), (1/60, uFsing, 2), (1/30, uCsing, 2), (1/30, uCsing, 2), (1/60, uFsing, 2),
        (1/60, uCsing, 2), (1/60, uFsing, 2), (1/30, uCsing, 2), (1/30, uCsing, 2), (1/60, uFsing, 2),
        (1/60, uCsing, 2), (1/60, uFsing, 2), (1/30, uCsing, 2), (1/30, uCsing, 2), (1/60, uFsing, 2),
        (1/60, uCsing, 2), (1/60, uFsing, 2), (1/30, uCsing, 2), (1/30, uCsing, 2), (1/60, uFsing, 2),
        (1/60, uCsing, 2), (1/60, uFsing, 2), (1/30, uCsing, 2), (1/30, uCsing, 2), (1/60, uFsing, 2),
        (1/60, uCsing, 2), (1/60, uFsing, 2), (1/30, uCsing, 2), (1/30, uCsing, 2), (1/60, uFsing, 2),
        (1/60, uCsing, 2), (1/60, uFsing, 2), (1/30, uCsing, 2), (1/30, uCsing, 2), (1/60, uFsing, 2),
        (1/60, uCsing, 2), (1/60, uFsing, 2), (1/30, uCsing, 2), (1/30, uCsing, 2), (1/60, uFsing, 2),

        (1/45, uF, 1), (1/15, uF, 1), (1/30, uF, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/30, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/30, uD5, 1),
        (1/45, uAb, 2), (1/15, uAb, 2), (1/30, uAb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/30, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/30, uD5, 1),

        (1/45, uF, 1), (1/15, uF, 1), (1/30, uF, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/30, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/30, uD5, 1),
        (1/45, uAb, 2), (1/15, uAb, 2), (1/30, uAb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/30, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/30, uD5, 1),

        (1/45, uF, 1), (1/15, uF, 1), (1/30, uF, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/30, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/30, uD5, 1),
        (1/45, uAb, 2), (1/15, uAb, 2), (1/30, uAb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/30, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/30, uD5, 1),

        (1/45, uF, 1), (1/15, uF, 1), (1/30, uF, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/30, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/30, uD5, 1),
        (1/45, uAb, 2), (1/15, uAb, 2), (1/30, uAb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/30, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/30, uD5, 1),

        (1/45, uF, 1), (1/15, uF, 1), (1/30, uF, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/30, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/30, uD5, 1),
        (1/45, uAb, 2), (1/15, uAb, 2), (1/30, uAb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/30, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/30, uD5, 1),

        (1/45, uF, 1), (1/15, uF, 1), (1/30, uF, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/30, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/30, uD5, 1),
        (1/45, uAb, 2), (1/15, uAb, 2), (1/30, uAb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/30, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/30, uD5, 1),

        (1/45, uF, 1), (1/15, uF, 1), (1/30, uF, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/30, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/30, uD5, 1),
        (1/45, uAb, 2), (1/15, uAb, 2), (1/30, uAb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/30, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/30, uD5, 1),

        (1/45, uF, 1), (1/15, uF, 1), (1/30, uF, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/30, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/30, uD5, 1),
        (1/45, uAb, 2), (1/15, uAb, 2), (1/30, uAb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/30, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/30, uD5, 1),

        (1/45, uF, 1), (1/15, uF, 1), (1/30, uF, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/30, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/30, uD5, 1),
        (1/45, uAb, 2), (1/15, uAb, 2), (1/30, uAb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/30, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/30, uD5, 1),

        (1/45, uF, 1), (1/15, uF, 1), (1/30, uF, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/30, uBb, 1), (1/15, uBb, 1), (1/15, uBb, 1), (1/30, uD5, 1),
        (1/45, uAb, 2), (1/15, uAb, 2), (1/30, uAb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/30, uDb, 2), (1/15, uDb, 2), (1/15, uDb, 2), (1/30, uD5, 1),

        (1/240, uF, 1)]

useSomebodyBeats = [(1/60, placeHolder, 1),  #3:08
        (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1),
        (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1),
        (1/180, uF, 1), (1/30, uF, 1), (1/30, uF, 1),
        (1/180, uF, 1), (1/30, uF, 1), (1/30, uF, 1),

        (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1),
        (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1),
        (1/180, uF, 1), (1/30, uF, 1), (1/30, uF, 1),
        (1/180, uF, 1), (1/30, uF, 1), (1/30, uF, 1),

        (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1),
        (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1),
        (1/180, uF, 1), (1/30, uF, 1), (1/30, uF, 1),
        (1/180, uF, 1), (1/30, uF, 1), (1/30, uF, 1),

        (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1),
        (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1),
        (1/180, uF, 1), (1/30, uF, 1), (1/30, uF, 1),
        (1/180, uF, 1), (1/30, uF, 1), (1/30, uF, 1),

        (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1), (1/30, uC, 1),
        (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1), (1/30, ue, 1),
        (1/240, uF, 1)]

incubusDriveBeats = [(1/60, placeHolder, 1),
        (1/30, ue, 1), (1/30, ue, 1), (1/45, ue, 1), (1/15, ue, 1), (1/15, ue, 1), (1/15, ue, 1), (1/30, ue, 1), (1/30, ue7, 1), (1/15, ue7, 1), (1/15, ue7, 1),
        (1/30, uC7, 1), (1/30, uC7, 1), (1/45, uC7, 1), (1/15, uC7, 1), (1/15, uC7, 1), (1/15, uC7, 1), (1/30, uC7, 1), (1/30, uA7, 1), (1/15, uA7, 1), (1/15, uA7, 1),
        (1/30, ue, 1), (1/30, ue, 1), (1/45, ue, 1), (1/15, ue, 1), (1/15, ue, 1), (1/15, ue, 1), (1/30, ue, 1), (1/30, ue7, 1), (1/15, ue7, 1), (1/15, ue7, 1),
        (1/30, uC7, 1), (1/30, uC7, 1), (1/45, uC7, 1), (1/15, uC7, 1), (1/15, uC7, 1), (1/15, uC7, 1), (1/30, uC7, 1), (1/30, uA7, 1), (1/15, uA7, 1), (1/15, uA7, 1),
        (1/30, ue, 1), (1/30, ue, 1), (1/45, ue, 1), (1/15, ue, 1), (1/15, ue, 1), (1/15, ue, 1), (1/30, ue, 1), (1/30, ue7, 1), (1/15, ue7, 1), (1/15, ue7, 1),
        (1/30, uC7, 1), (1/30, uC7, 1), (1/45, uC7, 1), (1/15, uC7, 1), (1/15, uC7, 1), (1/15, uC7, 1), (1/30, uC7, 1), (1/30, uA7, 1), (1/15, uA7, 1), (1/15, uA7, 1),
        (1/30, ue, 1), (1/30, ue, 1), (1/45, ue, 1), (1/15, ue, 1), (1/15, ue, 1), (1/15, ue, 1), (1/30, ue, 1), (1/30, ue7, 1), (1/15, ue7, 1), (1/15, ue7, 1),
        (1/30, uC7, 1), (1/30, uC7, 1), (1/45, uC7, 1), (1/15, uC7, 1), (1/15, uC7, 1), (1/15, uC7, 1), (1/30, uC7, 1), (1/30, uA7, 1), (1/15, uA7, 1), (1/15, uA7, 1),
        (1/30, uC7, 1), (1/30, uC7, 1), (1/45, uC7, 1), (1/15, uC7, 1), (1/30, uC7, 1), (1/30, uC7, 1),
        (1/240, uA7, 1)]




jingleBellsPathToSong = 'jingle_bells.mid'
twinkleStarPathToSong = 'twinkle_twinkle.mid'
merryChristmasPathToSong = 'merry_christmas.mp3'
greenslevesPathToSong = 'greensleves.mid'
teenSpiritPathToSong = 'teen_spirit.wav'
useSomebodyPathToSong = 'use_somebody.wav'

sm.add_widget(SongSelectionScene(name='song_selection')) # adds MainScene to screenmanager
#sm.add_widget(AnimateScene(name='jingleBells', beats = jingleBellsBeats, bpm = 132, pathToSong = jingleBellsPathToSong, fileName = 'jingle_bells'))
#sm.add_widget(AnimateScene(name='twinkleStar', beats = twinkleBeats, bpm = 108, pathToSong = twinkleStarPathToSong, fileName = 'twinkle_twinkle'))
#sm.add_widget(AnimateScene(name='greensleeves', beats = greenslevesBeats, bpm = 131.25, pathToSong = greenslevesPathToSong, fileName = 'greensleves'))
sm.add_widget(AnimateScene(name='incubusDrive', beats = incubusDriveBeats, bpm = 108, pathToSong = twinkleStarPathToSong, fileName = 'twinkle_twinkle'))
sm.add_widget(AnimateScene(name='useSomebody', beats = useSomebodyBeats, bpm = 112, pathToSong = useSomebodyPathToSong, fileName = 'use_somebody'))
sm.add_widget(AnimateScene(name='teenSpirit', beats = teenSpiritBeats, bpm = 131.25, pathToSong = teenSpiritPathToSong, fileName = 'greensleves'))
#teen spirit bpm 131.25



if __name__ == '__main__':
    GuitarUI().run()

















#old beats
# jingleBellsBeats = [1/60,
#         1/60, 1/60, 1/120,
#         1/60, 1/60, 1/120,
#         1/60, 1/60, 1/60, 1/60, 1/120, 1/120,
#         1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/120,
#         1/120,
#         1/60, 1/60, 1/120,
#         1/60, 1/60, 1/120,
#         1/60, 1/60, 1/60, 1/60, 1/120, 1/120,
#         1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/120]
# twinkleBeats = [1/60,
#         1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/120,
#         1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/120,
#         1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/120,
#         1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/120,
#         1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/120,
#         1/60, 1/60, 1/60, 1/60, 1/60, 1/60, 1/120]
# merryChristmasBeats = [1/60,
#         1/60,
#         1/60, 1/30, 1/30, 1/30, 1/30, 1/60, 1/60, 1/60,
#         1/60, 1/30, 1/30, 1/30, 1/30, 1/60, 1/60, 1/60,
#         1/60, 1/30, 1/30, 1/30, 1/30, 1/60, 1/60, 1/30, 1/30,
#         1/60, 1/60, 1/60, 1/120, 1/60,
#         1/60, 1/60, 1/60, 1/120, 1/60,
#         1/60, 1/60, 1/60, 1/120, 1/60,
#         1/60, 1/30, 1/30, 1/30, 1/30, 1/60, 1/60, 1/30, 1/30,
#         1/60, 1/60, 1/60]
# greenslevesBeats = [1/60,
#         1/60,
#         1/120, 1/60, 1/90, 1/30, 1/60,
#         1/120, 1/60, 1/90, 1/30, 1/60,
#         1/120, 1/60, 1/90, 1/30, 1/60,
#         1/120, 1/60, 1/120,
#
#         1/60,
#         1/120, 1/60, 1/90, 1/30, 1/60,
#         1/120, 1/60, 1/90, 1/30, 1/60,
#         1/90, 1/30, 1/60, 1/90, 1/30, 1/60,
#         1/180, 1/180,
#
#         1/180, 1/90, 1/30, 1/60,
#         1/120, 1/60, 1/90, 1/30, 1/60,
#         1/120, 1/60, 1/90, 1/30, 1/60,
#         1/120, 1/60, 1/180,
#
#         1/180, 1/90, 1/30, 1/60,
#         1/120, 1/60, 1/90, 1/30, 1/60,
#         1/90, 1/30, 1/60, 1/90, 1/30, 1/60,
#         1/180, 1/180]
