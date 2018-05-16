# ////////////////////////////////////////////////////////////////
# //                     IMPORT STATEMENTS                      //
# ////////////////////////////////////////////////////////////////
from kivy.app import App
from kivy.lang import Builder
from kivy.core.window import Window
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.graphics import *
from threading import Thread
import Stepper
import Manager

carriageStepper = Stepper.Stepper()

carriagePosition1 = 230
carriagePosition2 = 194
carriagePosition3 = 137
carriagePosition4 = 110

#start communications with the Arduino
man = Manager.Manager()
man.start()
man.set_state('PISTON')

# ////////////////////////////////////////////////////////////////
# //            DECLARE APP CLASS AND SCREENMANAGER             //
# //                     LOAD KIVY FILE                         //
# ////////////////////////////////////////////////////////////////

def moveCarriage():
    carriageStepper.goToPosition(MainScreen.carriagePosition)

    
def move_carriage_thread(*largs):
    Thread(target = moveCarriage).start()
    
def home():
    carriageStepper.home(0)
    
def retractPistons():
    man.set_event('retractAll')

sm = ScreenManager()

class MyApp(App):
    def build(self):
        return sm

Builder.load_file('main.kv')
Window.clearcolor = (0.1, 0.1, 0.1, 1) # (DARKGREY)

def quitAll():
    # free stepper motors, etc. before quit()
    quit() # quits program

class MainScreen(Screen):
    MainScreen.carriagePosition = 0
    
    #Each method retracts pistons, sets carriage position then initiates threading to simultaneously
    #call Arduino event to fire the correct pistons
    
    def exitProgram(self):
        quitAll()
    
    def playaChord(self):
        retractPistons()
        
        #MainScreen.carriagePosition = 1
        #Clock.schedule_once(move_carriage_thread, 0)
        man.set_event('playaChord')
    
    def playFChord(self):
        global carriagePosition
        retractPistons()
        
        #MainScreen.carriagePosition = 1
        #Clock.schedule_once(move_carriage_thread, 0)
        man.set_event('playFChord')
    
    def playBbChord(self):
        global carriagePosition
        
        retractPistons()
        #MainScreen.carriagePosition = 1
        #Clock.schedule_once(move_carriage_thread, 0)
        man.set_event('playBbChord')
    
    def playD5Chord(self):
        retractPistons()
        
        #MainScreen.carriagePosition = 1
        #Clock.schedule_once(move_carriage_thread, 0)
        man.set_event('playD5Chord')
    
    def playAbChord(self):
        retractPistons()
        
        #MainScreen.carriagePosition = 1
        #Clock.schedule_once(move_carriage_thread, 0)
        man.set_event('playAbChord')
    
    def playDbChord(self):
        retractPistons()
        
        #MainScreen.carriagePosition = 1
        #Clock.schedule_once(move_carriage_thread, 0)
        man.set_event('playDbChord')
    
    def playCChord(self):
        retractPistons()
        
        #MainScreen.carriagePosition = 1
        #Clock.schedule_once(move_carriage_thread, 0)
        man.set_event('playCChord')
    
    def playeChord(self):
        retractPistons()
        
        #MainScreen.carriagePosition = 1
        #Clock.schedule_once(move_carriage_thread, 0))
        man.set_event('playeChord')

Window.clearcolor = (1, 1, 1, 1) # (WHITE)        
sm.add_widget(MainScreen(name = 'main'))

# ////////////////////////////////////////////////////////////////
# //                          RUN APP                           //
# ////////////////////////////////////////////////////////////////
home()
MyApp().run()
