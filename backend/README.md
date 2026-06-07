# qrevents Digital Backend (Django REST Framework)

This is the B2B backend for the **qrevents** platform. It provides the administrative layer for businesses to manage campaigns, loyalty programs, discovery routes, and customer analytics. It also serves as the data provider for the **qrevents Hunt** mobile application.

---

## 🚀 Tech Stack

- **Framework**: Django 5.0+
- **API**: Django REST Framework (DRF)
- **Authentication**: JWT (SimpleJWT)
- **Database**: SQLite (Development) / PostgreSQL (Production ready)
- **Features**: Geofencing support, Automated Analytics, Media Management, Signals for File Cleanup.

---

## 🛠️ Getting Started

### 1. Prerequisites
Ensure you have Python 3.10+ and `pip` installed.

### 2. Installation
```bash
# Navigate to the backend directory
cd backend

# Create a virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Database Setup
```bash
# Generate migrations
python manage.py makemigrations accounts dashboard

# Apply migrations
python manage.py migrate

# Create a superuser (for admin access)
python manage.py createsuperuser
```

### 4. Seed Demo Data (Highly Recommended)
Generate 14 days of realistic interaction, redemption, and analytics data to test the dashboard immediately.
```bash
python manage.py seed_data
```

### 5. Run the Server
```bash
python manage.py runserver
```
The API will be available at `http://127.0.0.1:8000/api/v1/`.

---

## 🔐 Authentication

The API uses **JWT Bearer Tokens**.
- **Login**: `POST /api/v1/auth/login/` (returns `access` and `refresh` tokens)
- **Register**: `POST /api/v1/auth/register/` (creates User + Business Profile)
- **Refresh**: `POST /api/v1/auth/refresh/`

All business endpoints require the `Authorization: Bearer <token>` header.

---

## 📡 API Endpoints

### Business Dashboard (Admin)
| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/stats/` | `GET` | High-level overview metrics. |
| `/analytics/` | `GET` | Detailed funnel and ROI data. |
| `/heatmap/` | `GET` | Geo-coordinates for interaction mapping. |
| `/business/` | `GET/PATCH` | Manage business profile and brand identity. |
| `/campaigns/` | `CRUD` | Manage geolocated and event-based drops. |
| `/loyalty/` | `CRUD` | Manage stamp cards and cashback programs. |
| `/routes/` | `CRUD` | Build discovery quests and art trails. |
| `/assets/` | `CRUD` | Upload GLB models and images. |
| `/team/` | `CRUD` | Manage staff access (Editor/Viewer). |
| `/customers/` | `GET` | View users interacting with your brand. |

### Hunt App (Consumer Integration)
| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/hunt/nearby/` | `GET` | Fetch active drops near user coordinates. |
| `/hunt/claim/` | `POST` | Claim a reward (increments claims). |
| `/hunt/log-interaction/` | `POST` | Record a scan or impression. |
| `/hunt/collect-stamp/` | `POST` | Update loyalty progress. |

---

## 📁 Project Structure
- `core/`: Global settings, URL routing, and WSGI/ASGI config.
- `accounts/`: User registration and JWT authentication logic.
- `dashboard/`: Core business models (Campaign, Loyalty, etc.) and analytics views.
- `media/`: Storage for uploaded assets and business logos.
- `dashboard/signals.py`: Handles automatic file deletion when objects are removed.

---

## 🛡️ Data Isolation & Security
Every request is filtered via `IsBusinessOwner` permissions. Users can only see or modify data belonging to their specific business ID, ensuring complete multi-tenant security.
