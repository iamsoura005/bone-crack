# RadiAI

RadiAI is a unified multi-modal radiology intelligence stack combining a FastAPI backend, modular ML inference layer, and a premium React + TypeScript dashboard. It supports bone & chest X-ray, chest & head CT, ECG, and brain MRI (classification + segmentation inspired by the reference Hugging Face Space).

## Project Layout

```
.
├── backend/            # FastAPI app, services, models, tests, smoke test
│   ├── app/
│   │   ├── api/        # REST endpoints
│   │   ├── core/       # configuration
│   │   ├── models/     # modality wrappers (TF / Torch + graceful stubs)
│   │   └── services/   # analyzer, routing, reports, history, explainability
│   ├── scripts/        # smoke_test.py uploads demo brain PNG
│   ├── storage/        # uploads, reports, history, logs (created at runtime)
│   └── requirements.txt
├── frontend/           # Vite + React + Tailwind dashboard
│   ├── src/components  # Upload, diagnosis, explainability, history, etc.
│   ├── src/hooks       # API integration via axios
│   └── tsconfig.json
├── models/             # placeholder for optional PyTorch (.pth) tumor weights
├── artifacts/demo      # sample brain PNG for smoke tests
├── *.h5                # provided Keras weights (BrainMRI, CT, ECG, Head CT)
└── README.md
```

## Prerequisites

- Python 3.11 (recommended) with virtualenv support
- Node.js ≥ 18
- (Optional) MongoDB URI if you want persistent history beyond JSON file
- Local `.h5` weights already placed in repository root as provided
- Optional PyTorch weights:
  - `models/brain_tumor/efficientnet_b3_cls.pth`
  - `models/brain_tumor/swin_unet_best.pth`

If the `.pth` files are missing, segmentation overlays fall back to a deterministic stub and the README/report call that out.

## Backend Setup

```bash
cd backend
python -m venv .venv
. .venv/Scripts/activate  # Windows
pip install -r requirements.txt
cp .env.example .env      # adjust if needed
uvicorn app.main:app --reload --port 8000
```

Environment variables (prefixed with `RADIAI_`) include:

- `APP_ENV`, `API_PORT`, `FRONTEND_ORIGIN`
- `STORAGE_ROOT`, `UPLOADS_DIR`, `REPORTS_DIR`, `HISTORY_PATH`, `LOGS_DIR`
- `MODELS_DIR`, `ARTIFACTS_DIR`
- `MONGO_URI` (optional)
- `PDF_SIGNATURE_PATH` (optional PNG for report footer)

### Smoke Test

With the backend running:

```bash
cd backend
python scripts/smoke_test.py --api-base http://localhost:8000
```

This uploads `artifacts/demo/sample_brain.png` and prints the JSON response (prediction, confidence, severity, explainability, report link).

### Tests

```bash
cd backend
pytest
```

## Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env   # ensure VITE_API_BASE_URL points to backend
npm run dev            # http://localhost:5173
```

The dashboard includes:

- Drag-and-drop upload with modality auto-detect status and error surfacing
- Diagnosis / Explainability / Report tabs with Framer Motion transitions
- MRI-focused explainability panel (classification + segmentation overlay preview)
- Severity meter, uncertainty badge, class probability bars
- Report download button calling `/api/report/{id}`
- History drawer synced from `/api/history`

### Frontend Tests & Lint

```bash
npm run lint
npm run test
```

## API Contract

- `GET /api/health` – service heartbeat
- `POST /api/analyze` – multipart upload, returns unified payload  
  `{ id, modality, prediction, confidence, uncertainty_flag, severity_score, explainability, class_probabilities, report, created_at }`
- `GET /api/history?limit=25` – recent analyses (Mongo if configured, JSON fallback)
- `GET /api/report/{id}` – PDF stream (reports stored under `backend/storage/reports`)
- `GET /api/models/status` – loaded weights and errors per modality
- Static explainability assets exposed via `/storage/...`

## Known Gaps / TODOs

- **Brain tumor segmentation `.pth` weights**: currently missing, so segmentation overlay uses a deterministic intensity-based stub. Drop the real EfficientNet-B3 / Swin-UNet weights into `models/brain_tumor/` and restart to enable genuine inference.
- **X-ray pretrained weights**: the ResNet-based wrappers load torchvision defaults; provide fine-tuned checkpoints to replace the fallback. Documented in code comments.
- **ECG waveform visualization**: the backend generates metadata only; extend to emit waveform PNG per study if the input data format is standardized.
- **Model calibration**: severity mapping currently derives from evaluation CSV heuristics; replace with clinically validated scoring once metrics are available.

Despite the placeholder behaviors above, the stack runs end-to-end (upload → inference stub or real weights → explainability → PDF report → history) using the provided assets.
