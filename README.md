# Advanced Inventory Management System (AIMS)

A highly scalable, robust inventory management solution designed to provide real-time tracking, validation, and analytics for complex supply chain operations. 

## 🏗 System Architecture

The system follows a modern decoupled architecture utilizing a React/TypeScript frontend and a Python backend, supported by PostgreSQL and Redis.

```mermaid
graph TD
    Client[Web Client - React/Vite] -->|REST API| API[API Gateway / Backend]
    API -->|Read/Write| DB[(PostgreSQL Database)]
    API -->|Cache/Sessions| Cache[(Redis Cache)]
    
    subgraph Frontend Services
        UI[UI Components]
        State[State Management]
        Router[React Router]
    end
    
    subgraph Backend Services
        Auth[Authentication & Authorization]
        Inventory[Inventory Management Service]
        Analytics[Analytics Engine]
        Validation[Validation Logic]
    end
```

## 🔄 Core Workflows

The application handles complex state transitions for demand requests, validations, and dispatches.

```mermaid
stateDiagram-v2
    [*] --> Draft: Create Demand
    Draft --> PendingValidation: Submit
    PendingValidation --> Approved: Control Officer Validates
    PendingValidation --> Rejected: Control Officer Rejects
    Approved --> Vouchered: Store Keeper Processes
    Vouchered --> Dispatched: Operations Dispatches
    Dispatched --> Completed: Receiver Acknowledges
```

## 🚀 Getting Started

### Prerequisites
- Node.js (v18+)
- Python (v3.10+)
- Docker & Docker Compose

### 1. Start Infrastructure Services
The project uses Docker Compose to easily spin up the database and cache.
```bash
docker-compose up -d
```
This will start:
- PostgreSQL on port 5432
- Redis on port 6379

### 2. Setup Backend
Navigate to the backend directory and set up the Python environment:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
# Run migrations and start the server
python main.py
```

### 3. Setup Frontend
Navigate to the frontend directory:
```bash
cd frontend
npm install
npm run dev
```
The application will be available at `http://localhost:5173`.

## 📖 User Manual

### Roles & Responsibilities

The system relies on role-based access to ensure separation of duties:

1. **Requester**: Responsible for creating initial demand requests for items.
2. **Control Officer (Validation)**: Reviews demands for accuracy, necessity, and budget availability. Can approve or reject demands.
3. **Store Keeper (Vouchers)**: Processes approved demands, allocates stock, and generates issue vouchers.
4. **Operations (Pack/Dispatch)**: Physically packs the items and dispatches them, updating the system tracking.

### Dashboard Overviews

- **Demands Dashboard**: Central hub for creating and tracking the status of your item requests.
- **Validation Dashboard**: Specialized view for Control Officers to quickly parse through pending approvals.
- **Voucher Dashboard**: Interface for Store Keepers to manage stock allocation and voucher generation.
- **Operations Dashboard**: Workflow tools for managing the physical packing and shipping of items.
- **Analytics & Search**: High-level metrics, stock level forecasting, and historical data retrieval using interactive charts.

### Common Tasks

#### Creating a Demand
1. Navigate to the **Demands Dashboard**.
2. Click **Create New Demand**.
3. Fill in the required item codes, quantities, and justifications.
4. Submit. The demand will transition to the `PendingValidation` state.

#### Validating a Demand
1. Log in as a Control Officer and navigate to the **Validation Dashboard**.
2. Select a pending demand.
3. Review the items and quantities.
4. Click **Approve** or **Reject** with comments.

## 🛠 Technology Stack

- **Frontend**: React 19, TypeScript, Vite, React Router, Recharts
- **Backend**: Python, PostgreSQL, Redis
- **Tooling**: Docker, npm, Oxlint
