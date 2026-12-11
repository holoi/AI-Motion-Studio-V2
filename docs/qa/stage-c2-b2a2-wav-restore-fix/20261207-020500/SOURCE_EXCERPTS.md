# C2-B2A2 WAV Restore Fix Source Excerpts

## modules/voice/backend/tts_engine.py :: imports including urlsplit/parse_qs
- line range: 18-36
- sha256: e7fce1030f04df90f1b30cafd1861784acaa8abbeb59b876971f1a10cba71eca
- bytes: 36266

```python
18: from config import (
19:     PIPER_DIR, OUTPUT_DIR, PIPER_SAMPLE_RATE, CROSS_FADE_MS, CUSTOM_DICT_DIR,
20:     FFMPEG_EXECUTABLE, FFPROBE_EXECUTABLE, setup_hf_env,
21: )
22: from backend_paths import TaskPathError, resolve_task_dir, resolve_task_file
23: from urllib.parse import parse_qs, urlsplit
24: 
25: 
26: AudioSegment.converter = str(FFMPEG_EXECUTABLE)
27: AudioSegment.ffprobe = str(FFPROBE_EXECUTABLE)
28: os.environ["PATH"] = os.pathsep.join([str(Path(AudioSegment.converter).parent), str(Path(AudioSegment.ffprobe).parent), os.environ.get("PATH", "")])
29: 
30: 
31: _NORMALIZER_CACHE = {}
32: 
33: def invalidate_normalizer_cache() -> None:
34:     """Force the next normalized request to load the current custom dictionaries."""
35:     _NORMALIZER_CACHE.clear()
36: 
```

## modules/voice/backend/tts_engine.py :: TaskManager validation + restore resolver + restore_unlocked
- line range: 648-746
- sha256: e7fce1030f04df90f1b30cafd1861784acaa8abbeb59b876971f1a10cba71eca
- bytes: 36266

```python
648: 
649: class TaskManager:
650:     def __init__(self):
651:         self._tasks: dict[str, dict] = {}
652:         self._lock = asyncio.Lock()
653: 
654:     def _validate_task_id(self, task_id: str) -> str:
655:         # Reuse backend_paths contract (^[0-9a-f]{12}$ + canonical containment).
656:         # Resolve is pure (no mkdir/write); only proves task dir is inside OUTPUT_DIR.
657:         resolve_task_dir(OUTPUT_DIR, task_id)
658:         return task_id
659: 
660:     def _manifest_path(self, task_id: str) -> Path:
661:         task_id = self._validate_task_id(task_id)
662:         return resolve_task_file(OUTPUT_DIR, task_id, "tts_task_manifest.json")
663: 
664:     def _task_dir_path(self, task_id: str) -> Path:
665:         return resolve_task_dir(OUTPUT_DIR, self._validate_task_id(task_id))
666: 
667:     def _resolve_restored_chunk_wav(self, task_id: str, audio_path: object) -> Optional[Path]:
668:         """Resolve a persisted chunk audio reference for restore.
669: 
670:         Contract (source-verified producer format): "/tts/download_file?path=<task_id>/<filename>".
671:         The reference is validated before any basename extraction or filesystem stat.
672:         Invalid/foreign/ambiguous references fail closed as missing (return None).
673:         """
674:         if not isinstance(audio_path, str) or not audio_path:
675:             return None
676:         ref = audio_path.strip()
677:         if not ref or "\x00" in ref:
678:             return None
679:         # Reject UNC/drive paths up front (no exists/stat).
680:         if ref.startswith(("\\\\", "//")):
681:             return None
682:         if len(ref) >= 2 and ref[1] == ":" and ref[0].isalpha():
683:             return None
684: 
685:         # Only accept the known producer format. Plain basename is NOT accepted because
686:         # no current producer was verified to persist it (would weaken path-integrity checks).
687:         # Leading "/" is allowed only for this exact URL endpoint shape.
688:         if not ref.startswith("/tts/download_file?"):
689:             return None
690:         try:
691:             parts = urlsplit(ref)
692:         except ValueError:
693:             return None
694:         if parts.scheme or parts.netloc:
695:             return None
696:         if parts.path != "/tts/download_file":
697:             return None
698:         qs = parse_qs(parts.query, keep_blank_values=True)
699:         values = qs.get("path")
700:         if not values or len(values) != 1:
701:             return None
702:         rel = values[0]
703:         if not isinstance(rel, str) or not rel or "\x00" in rel:
704:             return None
705:         # Validate the full relative path before extracting filename.
706:         if os.path.isabs(rel) or rel.startswith(("\\\\", "//")):
707:             return None
708:         if len(rel) >= 2 and rel[1] == ":" and rel[0].isalpha():
709:             return None
710:         normalized = rel.replace("\\", "/")
711:         segments = normalized.split("/")
712:         # Expected exact shape: <task_id>/<filename>
713:         if len(segments) != 2:
714:             return None
715:         ref_task_id, filename = segments
716:         if ref_task_id != task_id:
717:             return None
718:         try:
719:             # resolve_task_file re-validates task_id + filename and proves canonical containment.
720:             return resolve_task_file(OUTPUT_DIR, task_id, filename)
721:         except TaskPathError:
722:             return None
723: 
724:     def _persist_unlocked(self, task_id: str) -> None:
725:         task_id = self._validate_task_id(task_id)
726:         task = self._tasks.get(task_id)
727:         if not task:
728:             return
729:         path = self._manifest_path(task_id)
730:         path.parent.mkdir(parents=True, exist_ok=True)
731:         temp = path.with_suffix(".tmp")
732:         temp.write_text(json.dumps(task, ensure_ascii=False, indent=2), encoding="utf-8")
733:         os.replace(temp, path)
734: 
735:     def _restore_unlocked(self, task_id: str) -> Optional[dict]:
736:         task_id = self._validate_task_id(task_id)
737:         path = self._manifest_path(task_id)
738:         if not path.exists():
739:             return None
740:         try:
741:             task = json.loads(path.read_text(encoding="utf-8"))
742:         except (OSError, ValueError):
743:             return None
744:         schema_version = int(task.get("schema_version", 1) or 1)
745:         for chunk in task.get("chunks", []):
746:             # Version 1 segment WAVs included pause_after.  Preserve that fact
```

## modules/voice/backend/main.py :: producer stores chunk audio_path as /tts/download_file?path=<task_id>/<filename>
- line range: 735-747
- sha256: 81cff5142fc09fc0a4cf45d47036b45c76dd91d785771c043d35a9bcd67b4d34
- bytes: 85917

```python
735:                     filename = f"chunk_{index}.wav"
736:                     spoken.export(str(task_dir(task_id) / filename), format="wav")
737:                     return index, filename, round(len(spoken) / 1000, 3), quality
738:                 completed_index, chunk_filename, chunk_dur, quality = await loop.run_in_executor(PIPER_EXECUTOR, _synth_one)
739:                 await task_manager.set_chunk_audio_with_quality(
740:                     task_id,
741:                     completed_index,
742:                     f"/tts/download_file?path={task_id}/{chunk_filename}",
743:                     duration=chunk_dur,
744:                     quality=quality,
745:                 )
746:                 await task_manager.update_chunk(task_id, completed_index, speech_duration=chunk_dur, pause_baked_in=False)
747:                 if quality.get("status") == "failed":
```

## modules/voice/backend/main.py :: regenerate stores same producer format
- line range: 916-930
- sha256: 81cff5142fc09fc0a4cf45d47036b45c76dd91d785771c043d35a9bcd67b4d34
- bytes: 85917

```python
916: 
917:         chunk_filename = f"chunk_{req.chunk_index}.wav"
918:         chunk_path = task_dir(req.task_id) / chunk_filename
919:         seg.export(str(chunk_path), format="wav")
920:         chunk_dur = round(len(seg) / 1000, 3)
921:         await task_manager.set_chunk_audio_with_quality(req.task_id, req.chunk_index, f"/tts/download_file?path={req.task_id}/{chunk_filename}", duration=chunk_dur, quality=quality)
922:         await task_manager.update_chunk(req.task_id, req.chunk_index, speech_duration=chunk_dur, pause_baked_in=False)
923:         await task_manager.recalc_progress(req.task_id)
924: 
925:         qs = quality["status"]
926:         return {"chunk_index": req.chunk_index, "status": "done" if qs != "failed" else "error", "audio_url": f"/tts/download_file?path={req.task_id}/{chunk_filename}", "quality_status": qs, "issues": quality["issues"], "voice_id": voice_id, "speed": speed, "pause_after": pause_after, "emotion": emotion}
927:     except Exception as e:
928:         await task_manager.set_chunk_error(req.task_id, req.chunk_index, str(e))
929:         raise HTTPException(500, str(e))
930:     finally:
```

## modules/voice/backend/backend_paths.py :: resolve_task_file / resolve_audio_path containment contract
- line range: 86-105
- sha256: a83b5a210ba8e3a139462b53f507a0cbf9c01104f5e762dbf015b93495395366
- bytes: 6846

```python
86: def resolve_task_dir(audio_root: str | Path, task_id: str) -> Path:
87:     """Resolve a task directory without creating it."""
88:     _validate_task_id(task_id)
89:     return _contained_path(audio_root, task_id)
90: 
91: 
92: def resolve_task_file(audio_root: str | Path, task_id: str, filename: str) -> Path:
93:     """Resolve one file directly inside a task directory without creating it."""
94:     _validate_task_id(task_id)
95:     normalized = _validate_relative_path(filename, "filename")
96:     if "/" in normalized:
97:         raise TaskPathError("filename must be a single path segment")
98:     return _contained_path(audio_root, f"{task_id}/{normalized}")
99: 
100: 
101: def resolve_audio_path(audio_root: str | Path, relative_path: str) -> Path:
102:     """Resolve a relative audio path and prove canonical containment."""
103:     normalized = _validate_relative_path(relative_path)
104:     return _contained_path(audio_root, normalized)
105: 
```

## tools/tests/test_c2b2a2_wav_restore_fix.py :: new WAV restore fix test (contract + invalid cases + alias regression)
- line range: 1-120
- sha256: 9074f5c98aa72fedcbcd33283ff51c951738e1d617006d0da53dfa94d42e52d4
- bytes: 10325

```python
1: import json
2: import os
3: import subprocess
4: import sys
5: import tempfile
6: import unittest
7: from pathlib import Path
8: 
9: REPO = Path(__file__).resolve().parents[2]
10: BACKEND = REPO / "modules" / "voice" / "backend"
11: TOOLS = REPO / "tools"
12: 
13: 
14: def _run_py(code: str, env_extra: dict, args=None, timeout=60):
15:     env = os.environ.copy()
16:     env.update(env_extra)
17:     env["PYTHONDONTWRITEBYTECODE"] = "1"
18:     cmd = [sys.executable, "-c", code] + (args or [])
19:     return subprocess.run(cmd, cwd=str(REPO), capture_output=True, text=True, env=env, timeout=timeout)
20: 
21: 
22: def _qa_env(qa_root: Path, run_id="run1"):
23:     return {
24:         "AMS_PATH_MODE": "qa",
25:         "AMS_QA_ROOT": str(qa_root),
26:         "AMS_QA_RUN_ID": run_id,
27:         "PYTHONPATH": os.pathsep.join([str(BACKEND), str(TOOLS), os.environ.get("PYTHONPATH", "" )]),
28:     }
29: 
30: 
31: IMPORT_SHIM = r"""
32: import sys, types, os, json, asyncio
33: for mod in ['onnxruntime','numpy','soundfile','pydub','piper','piper.config','tts_quality_checker']:
34:     if mod not in sys.modules:
35:         m = types.ModuleType(mod)
36:         if mod == 'numpy':
37:             m.ndarray = object; m.zeros=lambda *a,**k:None; m.array=lambda *a,**k:None
38:         if mod == 'pydub':
39:             class _Seg:
40:                 @staticmethod
41:                 def from_wav(*a,**k): return _Seg()
42:                 @staticmethod
43:                 def from_file(*a,**k): return _Seg()
44:                 @staticmethod
45:                 def silent(*a,**k): return _Seg()
46:                 def export(self,*a,**k): return None
47:                 def __add__(self,o): return self
48:             m.AudioSegment=_Seg
49:         if mod == 'piper':
50:             m.PiperVoice=object; m.PiperConfig=object
51:         if mod == 'piper.config':
52:             class _E: ESPEAK='espeak'
53:             m.PhonemeType=_E; m.SynthesisConfig=object
54:         if mod=='tts_quality_checker':
55:             m._WAV_RE=__import__('re').compile(r'^chunk_(\d+)\.wav$')
56:         sys.modules[mod]=m
57: sys.path.insert(0, r'{backend}')
58: sys.path.insert(0, r'{tools}')
59: """.replace('{backend}', str(BACKEND)).replace('{tools}', str(TOOLS))
60: 
61: 
62: class WavRestoreFixTests(unittest.TestCase):
63:     def test_valid_current_format_and_plain_basename_policy(self):
64:         with tempfile.TemporaryDirectory() as td:
65:             qa_root = Path(td) / 'qa'; qa_root.mkdir()
66:             code = IMPORT_SHIM + r"""
67: import asyncio, json, os
68: from pathlib import Path
69: from config import OUTPUT_DIR
70: from tts_engine import TaskManager
71: async def main():
72:     tm = TaskManager()
73:     tid='0123456789ab'
74:     td = Path(OUTPUT_DIR)/tid
75:     td.mkdir(parents=True, exist_ok=True)
76:     (td/'chunk_0.wav').write_bytes(b'RIFF legit')
77:     # valid producer format
78:     manifest={'schema_version':2,'task_id':tid,'status':'paused','chunks':[{'status':'done','audio_path':f'/tts/download_file?path={tid}/chunk_0.wav','duration':1.0,'pause_after':0.0,'pause_baked_in':False,'speech_duration':1.0}]}
79:     (td/'tts_task_manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
80:     restored = await tm.get(tid)
81:     # plain basename (legacy? not producer-verified) must NOT be accepted as done reference
82:     manifest2={'schema_version':2,'task_id':tid,'status':'paused','chunks':[{'status':'done','audio_path':'chunk_0.wav','duration':1.0,'pause_after':0.0,'pause_baked_in':False,'speech_duration':1.0}]}
83:     (td/'tts_task_manifest.json').write_text(json.dumps(manifest2), encoding='utf-8')
84:     tm._tasks.pop(tid,None)
85:     restored2 = await tm.get(tid)
86:     print(json.dumps({
87:         'valid': restored['chunks'][0],
88:         'plain': restored2['chunks'][0],
89:     }))
90: asyncio.run(main())
91: """
92:             r = _run_py(code, _qa_env(qa_root))
93:             self.assertEqual(r.returncode, 0, r.stdout + '\n' + r.stderr)
94:             obj = json.loads(r.stdout.strip().splitlines()[-1])
95:             self.assertEqual(obj['valid']['status'], 'done')
96:             self.assertIn('/tts/download_file?path=0123456789ab/chunk_0.wav', obj['valid']['audio_path'])
97:             # plain basename is not an evidenced producer format -> fail closed (missing)
98:             self.assertEqual(obj['plain']['status'], 'pending')
99:             self.assertIsNone(obj['plain']['audio_path'])
100: 
101:     def test_invalid_references_rejected_no_alias(self):
102:         with tempfile.TemporaryDirectory() as td:
103:             qa_root = Path(td) / 'qa'; qa_root.mkdir()
104:             code = IMPORT_SHIM + r"""
105: import asyncio, json
106: from pathlib import Path
107: from config import OUTPUT_DIR
108: from tts_engine import TaskManager
109: async def main():
110:     tm = TaskManager()
111:     tid='0123456789ab'
112:     td = Path(OUTPUT_DIR)/tid
113:     td.mkdir(parents=True, exist_ok=True)
114:     (td/'chunk_0.wav').write_bytes(b'RIFF legit')
115:     outside = Path(OUTPUT_DIR).parent/'outside'
116:     outside.mkdir(parents=True, exist_ok=True)
117:     (outside/'chunk_0.wav').write_bytes(b'RIFF outside')
118:     sib = Path(OUTPUT_DIR)/'bbbbbbbbbbbb'
119:     sib.mkdir(parents=True, exist_ok=True)
120:     (sib/'chunk_0.wav').write_bytes(b'RIFF sib')
```
