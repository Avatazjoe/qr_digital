# qrevents Digital Platform

The business and administrative hub for the qrevents ecosystem. This platform allows businesses to create geolocated reward drops, manage discovery routes, track loyalty programs, and analyze real-time foot traffic interaction.

## 🏗️ Project Structure

- **`/backend`**: Django REST Framework API. Handles data persistence, JWT authentication, geofencing logic, and analytics aggregation.
- **`/frontend`**: Vue 3 + Vite + Tailwind CSS dashboard. Provides a reactive interface for business owners and staff.
- **`/tasks`**: Project management and documentation of implementation steps.

---

## 🚀 Getting Started

### 1. Backend Setup (Django)
```bash
cd backend
pip install -r requirements.txt
python manage.py makemigrations accounts dashboard
python manage.py migrate
python manage.py seed_data      # Optional: Populates 14 days of demo activity
python manage.py runserver
```
API Root: `http://127.0.0.1:8000/api/v1/`

### 2. Frontend Setup (Vue 3)
```bash
cd frontend
npm install
npm run dev
```
Dashboard: `http://localhost:5173/`

---

## 🔒 Security & Data
The platform is built with **multi-tenancy** at its core.
- **Data Isolation**: Businesses and their staff can only access data belonging to their specific organization.
- **Authentication**: Stateless JWT-based auth via SimpleJWT.
- **Permissions**: Granular checks ensure only authorized roles (Owner/Editor) can modify content.

---

## 📱 Mobile Integration (qrevents Hunt)
The backend provides a dedicated suite of endpoints for the consumer-facing mobile app:
- Proximity-based discovery (`/hunt/nearby/`)
- Real-time interaction logging (`/hunt/log-interaction/`)
- Reward redemption and claim snapshots (`/hunt/claim/`)
- Digital loyalty stamp accumulation (`/hunt/collect-stamp/`)
