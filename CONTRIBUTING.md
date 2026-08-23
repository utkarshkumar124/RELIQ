# Contributing to RELIQ

Thank you for your interest in contributing to **RELIQ — The AI Agent Reliability Lab**! 

RELIQ is built to provide rigorous, standardized, two-tier deterministic and semantic reliability evaluation for autonomous agents.

---

## 🛠️ Development Setup

### 1. Prerequisites
- **Python**: `3.11+`
- **Node.js**: `20+` & `npm 10+`
- **Git**

### 2. Backend Setup
```bash
# Navigate to backend and create virtual environment
cd backend
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run test suite
pytest tests/
```

### 3. Frontend Setup
```bash
# Navigate to frontend and install packages
cd frontend
npm install

# Start development server
npm run dev
```

---

## 🧪 Testing Guidelines

Every contribution must pass the test suite:
- **Unit Tests**: Ensure all evaluator engines (Tool Selection, Policy Compliance, Severity, Reliability) have isolated unit coverage in `backend/tests/unit/`.
- **Integration Tests**: Verify end-to-end trace collection, mutation pipelines, and API routes in `backend/tests/integration/`.
- **Frontend Type Safety**: Run `npm run build` in `frontend/` to ensure zero TypeScript build errors.

---

## 📐 Pull Request Guidelines

1. **Branch Naming**:
   - `feature/your-feature-name`
   - `fix/issue-description`
   - `docs/update-methodology`
2. **Commit Messages**: Write clear, descriptive semantic commit messages (e.g., `feat(engine): add entropy penalty parameter`).
3. **PR Verification**: Verify that the GitHub Actions CI pipeline passes before requesting review.

---

## 📄 License
By contributing, you agree that your contributions will be licensed under the project's **MIT License**.
