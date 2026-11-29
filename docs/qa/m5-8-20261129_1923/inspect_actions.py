import json
lib = json.load(open('v2/data/scene-library.json', encoding='utf-8'))
for a in lib.get('actions', []):
    if a.get('id') in {'idle','march','wave','speak','sitDown','standUp','bark'}:
        print(json.dumps(a, ensure_ascii=False))
