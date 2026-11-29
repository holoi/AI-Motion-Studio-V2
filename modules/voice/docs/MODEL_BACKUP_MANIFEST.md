# Voice model backup manifest (local V2 / TaoGiongDoc integration)

Created for the GitHub checkpoint of 2026-11-29. Nothing is deleted locally.

## Tracked artifacts in `modules/voice/`

24 tracked files include backend source (`backend/*.py`), Piper integration (`taogiongdoc/*.py`), requirements, bootstrap launcher, custom dictionary samples, source docs, `SOURCE_LICENSE.txt` (Apache 2.0 for the source engine) and the four model files below.

| File | Bytes | SHA-256 |
|---|---:|---|
| `models/piper/minhquang.onnx` | 63,516,050 | `0a559df4c4eaab442e0d2007f32888f87567900dfe1a4e9f1632f64070090e17` |
| `models/piper/ngochuyen.onnx` | 63,516,050 | `2140977786d76d834736c059dacfa553d4931dac2b2c7aaaea438bb2aa9da697` |
| `models/piper/minhquang.onnx.json` | 4,855 | `971f57f8d504223fee5b40d664f503cf769baf7db21f7d2ae0554a75d07de2f8` |
| `models/piper/ngochuyen.onnx.json` | 4,855 | `971f57f8d504223fee5b40d664f503cf769baf7db21f7d2ae0554a75d07de2f8` |

## Distribution status

- Each ONNX file is ~60.6 MiB, below GitHub's 100 MiB per-file limit. They were already present in local commit history before this backup; the backup does not rewrite that history.
- The source engine license is Apache 2.0 (`SOURCE_LICENSE.txt`). A separate explicit license for the two voice models was not found in the repository; model redistribution permission is therefore **unverified**. Do not assume a model license grant from the source license.
- Because the blobs already exist in local history, pushing the backup branch uploads them. If the user later determines that redistribution is not permitted, remove the branch/repository contents through GitHub settings and keep the local copies; do not rewrite local history automatically.

## Restore guidance

1. Clone the backup branch (or copy the local `modules/voice/` directory).
2. Verify each file against the SHA-256 values above.
3. Install `modules/voice/requirements.txt` into a local virtual environment; do not commit `.venv/`.
4. Start with `modules/voice/bootstrap.bat` / the Studio launcher. Model discovery reads `models/piper/*.onnx` and the matching `.json` configs.
5. Generated audio under `modules/voice/data/audio/` is intentionally ignored and must be regenerated; user audio is never uploaded.
