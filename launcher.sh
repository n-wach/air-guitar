cd $(dirname $(readlink -f "$0"))

export PYTHONPATH="$(pwd)"

cd GUI
python3 main.py
