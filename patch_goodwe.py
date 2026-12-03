import os
import json

CONFIG_PATH = '/home/orangepi/flask/config/app_settings.json'

with open(CONFIG_PATH, 'r') as f:
    data = json.load(f)

if 'solar' not in data:
    data['solar'] = {}

# Replace these strings with your active SEMS credentials:
NEW_ACCOUNT = os.environ.get("GOODWE_ACCOUNT")
NEW_PASSWORD = os.environ.get("GOODWE_PASSWORD")

data['solar']['account'] = NEW_ACCOUNT
data['solar']['password'] = NEW_PASSWORD

with open(CONFIG_PATH, 'w') as f:
    json.dump(data, f, indent=4)

print("Updated SEMS credentials successfully.")
