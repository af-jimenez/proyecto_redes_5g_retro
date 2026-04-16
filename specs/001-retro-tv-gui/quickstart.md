# Quickstart: 5G Retro GUI

## Installation

1. Enter folder: `cd retro_gui`
2. Prepare environment: `python3.10 -m venv venv`
3. Activate: `source venv/bin/activate`
4. Install reqs: `pip install pygame requests networkx`

## Run

Execute with elevated permissions so `docker_control.py` commands require no user password:
```bash
sudo env "PATH=$PATH" ./venv/bin/python main.py
```
