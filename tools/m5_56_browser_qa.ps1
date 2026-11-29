$ErrorActionPreference = 'Stop'
$chrome = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
$base = 'http://127.0.0.1:8300/v2/'
$out = 'docs/qa/m5-6-20261129_1218/screenshots'
New-Item -ItemType Directory -Force -Path $out | Out-Null

$scriptEval = @'
(() => {
  const before = window.__m5Ready ? window.__m5Ready.dialogueLines : null;
  document.getElementById('addDlgLine').click();
  const after = document.querySelectorAll('#dlgReview [data-line]').length;
  const del = document.querySelector('#dlgReview button[data-del]:last-child');
  if (del) del.click();
  const restored = document.querySelectorAll('#dlgReview [data-line]').length;
  return { page: 'script', mode: document.getElementById('uiMode').value,
    visibleEditor: window.__m5Ready ? window.__m5Ready.visibleEditor : null,
    before, after, restored, action: 'add line then delete added draft line' };
})()
'@
$voiceEval = @'
(() => {
  const s = window.__voiceState || {};
  document.getElementById('dlgRefresh').click();
  return { page: 'voice', mode: s.dialogueMode, dialogueLines: s.dialogueLines,
    dialogueMerged: s.dialogueMerged, narrationHidden: document.getElementById('narrationLayout').hidden,
    dialogueVisible: !document.getElementById('dialogueStudio').hidden,
    action: 'clicked Refresh dialogue status' };
})()
'@
$timelineEval = @'
(() => {
  const box = document.getElementById('subtitleToggle');
  const before = box.checked;
  box.click();
  const after = box.checked;
  box.click();
  return { page: 'timeline', ready: window.__m5Ready, subtitleBefore: before,
    subtitleAfter: after, subtitleRestored: box.checked === before,
    action: 'toggled subtitle checkbox and restored it' };
})()
'@

python tools/chrome_run.py ($base + 'script.html?pid=p6fd18ed3191') --chrome $chrome --wait-js "window.__m5Ready && window.__m5Ready.page === 'script'" --eval $scriptEval --screenshot "$out/script-dialogue.png" --size 1440x900 --timeout 35 | Tee-Object -FilePath "$out/script-action.json"
python tools/chrome_run.py ($base + 'voice.html?pid=p6fd18ed3191') --chrome $chrome --wait-js "window.__voiceState && window.__voiceState.dialogueLines === 6" --eval $voiceEval --screenshot "$out/voice-dialogue.png" --size 1440x900 --timeout 35 | Tee-Object -FilePath "$out/voice-action.json"
python tools/chrome_run.py ($base + 'timeline.html?pid=p6fd18ed3191') --chrome $chrome --wait-js "window.__m5Ready && window.__m5Ready.page === 'timeline'" --eval $timelineEval --screenshot "$out/timeline.png" --size 1440x900 --timeout 35 | Tee-Object -FilePath "$out/timeline-action.json"
