print("animate left")
    #animtion 1: go to position x=0, y=0 from current starting position defined in kivy, for duration 2 seconds
    animation = Animation(x=self.getWindowWidth()/2, y=0, duration=2)
    print("animate down")
    #animation 2: over 0.01 seconds, shrink down to size zero
    animation += Animation(size=(0, 0), duration=0.01)

    print("animate right")
    #animation 3: over 0.01 seconds, go to position halfway across the window screen in the x direction, zero in y direction
    animation += Animation(x=self.getWindowWidth(), y=0, duration=0.01)
    print("animate big")
    #animation 4: over 0.01 seconds, animate back to original size (the one originally defined in the kivy)
    animation += Animation(size=(10, 1000), duration=0.01)
