import json
p = 'docs/qa/milestone-5-6-verification.json'
r = json.load(open(p, encoding='utf-8'))
job = json.load(open('docs/qa/m5-6-20261129_1218/render-job.json', encoding='utf-8-sig'))
r['checks']['F_render'] = {
    'status': job.get('status'), 'job': job.get('id'), 'output': job.get('output'),
    'outputSha256': job.get('outputSha256'), 'verify': job.get('verify'),
    'ffprobe': {'duration': '12.533333', 'fps': '30/1', 'width': 1920,
                'height': 1080, 'videoCodec': 'h264', 'audioCodec': 'aac',
                'sampleRate': '44100', 'channels': 1},
    'decode': 'PASS',
    'contactSheet': 'docs/qa/m5-6-20261129_1218/contact-sheet.png',
    'contactSheetNotes': 'docs/qa/m5-6-20261129_1218/contact-sheet-notes.txt',
    'qaMp4Copy': 'docs/qa/m5-6-20261129_1218/dialogue-qa.mp4',
}
r['checks']['E_browser_qa'] = {
    'pages': ['Script Studio', 'Voice Studio', 'Timeline & Preview'],
    'script': {'mode': 'dialogue', 'visibleEditor': 'dialogue', 'dialogueLinesBefore': 6,
               'dialogueLinesAfterAdd': 7, 'dialogueLinesRestored': 6,
               'action': 'add then delete a draft line',
               'screenshot': 'docs/qa/m5-6-20261129_1218/screenshots/script-dialogue.png'},
    'voice': {'mode': 'dialogue', 'narrationHidden': True, 'dialogueVisible': True,
              'dialogueLines': 6, 'dialogueMerged': True,
              'action': 'clicked Refresh dialogue status',
              'screenshot': 'docs/qa/m5-6-20261129_1218/screenshots/voice-dialogue.png'},
    'timeline': {'project': 'p6fd18ed3191', 'tracks': 8,
                 'action': 'toggled subtitle checkbox and restored it',
                 'screenshot': 'docs/qa/m5-6-20261129_1218/screenshots/timeline.png'},
    'narrationMode': 'Narration Mode retained as the default editor; structured dialogue editor hidden in that mode.',
}
r['acceptanceStatus'] = {
    'DIALOGUE_SOURCE_OF_TRUTH_STATUS': 'PASS',
    'DIALOGUE_UI_STATUS': 'PARTIAL',
    'NARRATION_UI_REGRESSION_STATUS': 'PARTIAL',
    'VOICE_MODEL_SWITCH_STATUS': 'PARTIAL',
    'SPEAKER_INSTANCE_MAPPING_STATUS': 'PASS',
    'SPEECH_ANIMATION_STATUS': 'PARTIAL',
    'LISTENER_REACTION_STATUS': 'PARTIAL',
    'NARRATOR_INDEPENDENCE_STATUS': 'PASS',
    'SPEECH_ACTION_CONCURRENCY_STATUS': 'PARTIAL',
    'CAMERA_CONTINUITY_STATUS': 'PARTIAL',
    'AUDIO_SYNC_STATUS': 'PASS',
    'SUBTITLE_SYNC_STATUS': 'PASS',
    'DIRECTOR_CONTEXT_STATUS': 'PASS',
    'DIRECTOR_VALIDATION_STATUS': 'PASS',
    'COMPILE_STATUS': 'PASS',
    'RENDER_STATUS': 'PASS',
    'TARGETED_REGRESSION_STATUS': 'PARTIAL',
    'SECURITY_STATUS': 'PASS',
    'TIMEOUT_POLICY_STATUS': 'PASS',
    'TECHNICAL_STATUS': 'PARTIAL',
    'VOICE_QUALITY_REVIEW_STATUS': 'PENDING',
    'VISUAL_REVIEW_STATUS': 'PENDING',
    'USER_ACCEPTANCE_STATUS': 'PENDING',
}
r['statusNote'] = ('PARTIAL/PENDING are intentional: voice quality, visual aesthetics and user acceptance '
                   'are not self-approved; single-line audio regeneration was skipped under the budget.')
with open(p, 'w', encoding='utf-8', newline='\n') as handle:
    json.dump(r, handle, ensure_ascii=False, indent=2)
    handle.write('\n')
print('VERIFICATION_UPDATED')
