# DDI Severity Prediction System

A hierarchical Drug-Drug Interaction (DDI) severity prediction system with a React frontend and FastAPI backend.

## Project Structure

- **`frontend/`**: React application (Vite) for the user interface.
- **`api.py`**: FastAPI backend service.
- **`inference.py`**: Core hierarchical inference logic (Severe vs Non-Severe -> Mild/Moderate).
- **`artifacts/`**: Directory containing trained model files (`.pkl`) and configuration (`.json`).

## Prerequisites

- **Python** (3.9+)
- **Node.js** (18+) and `npm`

## Installation & Setup

### 1. Clone the Repository
```bash
git clone <repository_url>
cd AIMLdrug5
```

### 2. Backend Setup
Set up the Python environment and start the API server.

```bash
# Optional: Create and activate a virtual environment
python -m venv venv
# Windows:
.\venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the API server (runs on port 8001 by default to avoid conflicts)
uvicorn api:app --reload --port 8001
```
The backend will be available at `http://localhost:8001`.
- **Swagger Documentation**: [http://localhost:8001/docs](http://localhost:8001/docs)

### 3. Frontend Setup
Set up the React frontend.

```bash
# Navigate to frontend directory
cd frontend

# Install Node modules
npm install

# Start the development server
npm run dev
```
The frontend usually starts at `http://localhost:5173`. Open this URL in your browser.

## Usage

1. Open the frontend URL (e.g., `http://localhost:5173`).
2. Enter two **Drug IDs** (e.g., `CID000002173` and `CID000003345`).
3. Click **Predict Severity**.
4. View the color-coded result, confidence score, and probability distribution.

## Troubleshooting

- **Port Conflicts**: If port 8001 is in use, change the port in the `uvicorn` command and update the `fetch` URL in `frontend/src/App.jsx`.
- **CORS Errors**: Ensure the backend is running and `api.py` includes `CORSMiddleware`.
- **Missing Artifacts**: Ensure the `artifacts/` folder contains `stage1_model.pkl`, `stage2_model.pkl`, `ordinal_encoder.pkl`, and `hierarchical_config.json`.
