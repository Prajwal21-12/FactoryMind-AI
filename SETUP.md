# FactoryMind AI setup

## 1. Unzip

Extract `factorymind.zip` to a folder named `factorymind-ai` (or any preferred folder). Open that folder in VS Code.

## 2. Configure environment

Copy `.env.example` to `.env` in the repository root. The default provider is `offline`; no API key is needed.

### Windows PowerShell

```powershell
Copy-Item .env.example .env
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

If activation is blocked in the current PowerShell process:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### Linux / macOS

```bash
cp .env.example .env
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend docs: http://localhost:8000/docs

## 3. Start frontend

Open a second terminal at the repository root.

```bash
cd frontend
npm install
npm run dev
```

## 4. Open browser

Open http://localhost:5173

The frontend Vite dev server proxies `/api` and `/ws` to `http://127.0.0.1:8000`.

## 5. Docker alternative

From the repository root:

```bash
docker compose up --build
```

Open http://localhost:5173. Stop containers with `docker compose down`.

## Optional NVIDIA NIM

Set these in root `.env`:

```env
LLM_PROVIDER=nim
NVIDIA_API_KEY=your_key
NVIDIA_MODEL=exact-model-id-from-your-NVIDIA-catalog
NVIDIA_BASE_URL=https://integrate.api.nvidia.com/v1
```

Restart the backend. The adapter uses the OpenAI-compatible chat completions interface. Confirm the current model identifier and endpoint support in https://build.nvidia.com/ and https://docs.api.nvidia.com/.

## OpenUSD and Omniverse

The application exposes `GET /api/digital-twin/export`. The `usd-core` dependency is used to author USDA when the package is available. If `pxr` cannot be installed on your platform, the generator has a plain USDA text fallback. Open the exported stage in USD Composer / Omniverse Kit. The script in `omniverse/factorymind_live.py` is intended to run in a Kit Python environment; a Nucleus server and an authenticated event bridge are required for real live synchronization.
