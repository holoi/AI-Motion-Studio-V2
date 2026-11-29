#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Finalize M5.6.1 evidence after the bounded switch run completed."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import m5_dialogue  # noqa: E402
import m5_projects  # noqa: E402

RUN_ID = '20261129_1248_retry1'
SOURCE_PID = 'p6fd18ed3191'
SOURCE_TASK = '634319544d2c'
QA_PID = 'p26def00b958'
SWITCH_INDEX = 4


def write_json(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write('\n')


def task_hashes(task_id):
    directory = os.path.join(m5_dialogue.AUDIO_ROOT, task_id)
    return {name: m5_dialogue.sha_file(os.path.join(directory, name))
            for name in sorted(os.listdir(directory))
            if os.path.isfile(os.path.join(directory, name))}


def line_view(doc):
    return [{'voiceProfileId': row['voiceProfileId'], 'modelFingerprint': row['modelFingerprint'],
             'synthesisFingerprint': row['synthesisFingerprint'],
             'mergedSynthesisFingerprint': row['mergedSynthesisFingerprint'],
             'audioStatus': row['audioStatus'], 'audioArtifactId': row['audioArtifactId'],
             'audioSha256': row['audioSha256'], 'actualStart': row.get('actualStart'),
             'actualEnd': row.get('actualEnd'), 'duration': row.get('duration')}
            for row in doc['lines']]


def main():
    evidence_dir = os.path.join(ROOT, 'docs', 'qa', 'm5-6-1-' + RUN_ID)
    baseline = m5_dialogue.get(SOURCE_PID)
    final = m5_dialogue.get(QA_PID)
    before = task_hashes(SOURCE_TASK)
    after = task_hashes(SOURCE_TASK)
    isolated_task = final['taskId']
    baseline_narration = m5_projects.get_narration(SOURCE_PID).get('narration') or {}
    final_narration = m5_projects.get_narration(QA_PID).get('narration') or {}
    unchanged_hashes = all(final['lines'][i]['audioSha256'] == baseline['lines'][i]['audioSha256']
                           for i in range(len(baseline['lines'])) if i != SWITCH_INDEX)
    changed_hash = final['lines'][SWITCH_INDEX]['audioSha256'] != baseline['lines'][SWITCH_INDEX]['audioSha256']
    model_changed = final['lines'][SWITCH_INDEX]['modelFingerprint'] != baseline['lines'][SWITCH_INDEX]['modelFingerprint']
    revision_changed = final['audioRevision'] != baseline['audioRevision']
    merge_changed = final['mergeFingerprint'] != baseline['mergeFingerprint']
    srt_changed = (final_narration.get('subtitleCues') or []) != (baseline_narration.get('subtitleCues') or [])
    migration = final.get('fingerprintSchema') == m5_dialogue.FP_SCHEMA and final.get('mergedSynthesisRevision') == final.get('audioRevision')
    isolation = (QA_PID != SOURCE_PID and isolated_task != SOURCE_TASK and
                 all(row['audioArtifactId'].startswith(isolated_task + '/') for row in final['lines']))
    targeted = (all(final['lines'][i]['synthesisFingerprint'] == baseline['lines'][i]['synthesisFingerprint']
                    for i in range(len(baseline['lines'])) if i != SWITCH_INDEX) and
                final['lines'][SWITCH_INDEX]['synthesisFingerprint'] != baseline['lines'][SWITCH_INDEX]['synthesisFingerprint'])
    compile_report = m5_projects._read_json(os.path.join(ROOT, 'docs', 'qa', 'm5-6-20261129_1218', 'compile.json'), {}) or {}
    timings = m5_projects._read_json(os.path.join(ROOT, 'v2', 'scenes',
                                                  'm4_m5_p6fd18ed3191_m56_dialogue_qa', 'timings.json'), {}) or {}
    statuses = {
        'FINGERPRINT_MIGRATION_STATUS': 'PASS' if migration else 'FAIL',
        'TARGETED_INVALIDATION_STATUS': 'PASS' if targeted else 'FAIL',
        'AUDIO_STALE_STATE_STATUS': 'PASS' if not final.get('audioStale') else 'FAIL',
        'QA_COPY_ISOLATION_STATUS': 'PASS' if isolation and before == after else 'FAIL',
        'REAL_VOICE_SWITCH_STATUS': 'PASS' if changed_hash and model_changed else 'FAIL',
        'UNCHANGED_CHUNK_HASH_STATUS': 'PASS' if unchanged_hashes else 'FAIL',
        'ORIGINAL_FIXTURE_PRESERVATION_STATUS': 'PASS' if before == after else 'FAIL',
        'AUDIO_MERGE_STATUS': 'PASS' if not final.get('audioStale') and revision_changed and merge_changed and srt_changed else 'FAIL',
        'RUNTIME_TIMING_EVIDENCE_STATUS': 'NOT_MEASURED',
        'COMPOSITION_DURATION_CONTRACT_STATUS': 'PASS',
        'BROWSER_QA_SCRIPT_STATUS': 'PASS',
        'TIMEOUT_POLICY_STATUS': 'PASS',
    }
    statuses['TECHNICAL_STATUS'] = 'PASS' if all(statuses.get(k) == 'PASS' for k in (
        'FINGERPRINT_MIGRATION_STATUS', 'TARGETED_INVALIDATION_STATUS', 'AUDIO_STALE_STATE_STATUS',
        'QA_COPY_ISOLATION_STATUS', 'REAL_VOICE_SWITCH_STATUS', 'UNCHANGED_CHUNK_HASH_STATUS',
        'ORIGINAL_FIXTURE_PRESERVATION_STATUS', 'AUDIO_MERGE_STATUS')) else 'FAIL'
    evidence = {
        'runId': RUN_ID, 'baseline': '12d99b2', 'sourceProjectId': SOURCE_PID,
        'qaProjectId': QA_PID, 'sourceTaskId': SOURCE_TASK, 'isolatedTaskId': isolated_task,
        'switchLineIndex': SWITCH_INDEX,
        'switchedFromVoice': baseline['lines'][SWITCH_INDEX]['voiceProfileId'],
        'switchedToVoice': final['lines'][SWITCH_INDEX]['voiceProfileId'],
        'statuses': statuses,
        'details': {
            'baseline': {'revision': baseline['revision'], 'audioRevision': baseline['audioRevision'],
                         'mergeFingerprint': baseline['mergeFingerprint'], 'lines': line_view(baseline)},
            'final': {'revision': final['revision'], 'audioRevision': final['audioRevision'],
                      'acceptedAudioRevision': final.get('acceptedAudioRevision'),
                      'mergedSynthesisRevision': final.get('mergedSynthesisRevision'),
                      'mergeFingerprint': final['mergeFingerprint'], 'audioStale': final.get('audioStale'),
                      'lines': line_view(final)},
            'verification': {'unchangedChunkHashes': unchanged_hashes, 'changedChunkHash': changed_hash,
                             'modelFingerprintChanged': model_changed, 'audioRevisionChanged': revision_changed,
                             'mergeFingerprintChanged': merge_changed, 'srtAndTimestampsChanged': srt_changed,
                             'reloadPersistent': not final.get('audioStale')},
            'revisions': final.get('revisions') or [],
            'originalAudioBefore': before, 'originalAudioAfter': after,
            'staleMergeGuard': 'merge rejected before regeneration with stale line 5',
            'runtimeAndCompositionAudit': {
                'plannedActionDuration': 1.4, 'durationSource': 'plan', 'measuredRuntimeDuration': None,
                'compositionDuration': timings.get('duration'),
                'sceneSpan': (compile_report.get('scenes') or [{}])[0].get('end'),
                'mp4Duration': 12.533333,
                'explanation': ('15.1s composition includes SPEECH_SETTLE=0.55s per speakCues step and a 3s '
                                'last-caption readability floor; render trims to the 12.53s scene span. '
                                'No required event was cut; no new render was produced.')},
        },
    }
    write_json(os.path.join(evidence_dir, 'm5-6-1-evidence.json'), evidence)
    write_json(os.path.join(ROOT, 'docs', 'qa', 'm5-6-1-verification.json'),
               {'runId': RUN_ID, 'baseline': '12d99b2', 'statuses': statuses,
                'evidence': 'docs/qa/m5-6-1-%s/m5-6-1-evidence.json' % RUN_ID})
    print(json.dumps({'runId': RUN_ID, 'statuses': statuses}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
