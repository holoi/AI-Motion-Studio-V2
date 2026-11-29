import json
p = json.load(open('v2/data/director/projects/m5_p26def00b958.json', encoding='utf-8'))
n = p['narration']
print('PROJECT', json.dumps({k: p.get(k) for k in ('id','name','orientation','resolution','fps','m5Handoff')}, ensure_ascii=False))
print('NARR', json.dumps({k: n.get(k) for k in ('duration','dialogueRevision','audio')}, ensure_ascii=False)[:1200])
print('SEGMENTS')
for s in n.get('segments', []):
    print(s.get('id'), s.get('start'), s.get('end'), repr(s.get('text',''))[:60])
print('BINDINGS')
d = n.get('dialogue') or {}
for b in d.get('instanceBindings', []):
    print(json.dumps(b, ensure_ascii=False))
c = json.load(open('v2/data/director/projects/m5_p26def00b958/context.json', encoding='utf-8'))
print('CTXREV', c.get('contextRevision'))
print('BACKGROUNDS', json.dumps(c['backgrounds'], ensure_ascii=False)[:1000])
print('SHOTS', json.dumps(c['cameras'].get('shotValues'), ensure_ascii=False))
print('ANTHRO', json.dumps(c['characters']['customAnthropomorphic'], ensure_ascii=False)[:1000])
