import os

os.chdir(os.path.dirname(__file__))
os.system("sudo -E PYTHONPATH=/home/pi/projects/Guitar/ startx $(which python3) main.py")

