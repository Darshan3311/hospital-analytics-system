# Hospital Analytics System
## NeuralBits Technologies Pvt Ltd - Python Query Challenge

### Overview
This is a complete implementation of the Hospital Analytics System for the NeuralBits Technologies Internship Challenge. The system includes:
- Dataset generator that creates 100,000+ patients across 5+ hospitals
- Each patient has exactly 5 medicines and 2 diagnoses as required
- RESTful API with FastAPI for all 7 required analytical queries
- Optimized MySQL database schema with proper indexes
- Efficient SQL queries designed for large datasets

### Requirements Met ✓
- ✅ Minimum 100,000 patients
- ✅ At least 5 hospitals
- ✅ Each patient has 5 different medicines
- ✅ Each patient has 2 diagnoses
- ✅ All 7 analytical queries implemented
- ✅ Query efficiency optimized with indexes

### Database Schema

**1. Hospital Table**
- `hospital_id`: Primary key
- `hospital_name`: Hospital name

**2. Patient Table**
- `patient_id`: Primary key
- `hospital_id`: Foreign key to hospitals
- `patient_name`: Full patient name
- `dob`: Date of birth
- `admission_datetime`: Admission date and time
- `discharge_datetime`: Discharge date and time

**3. Diagnosis Table**
- `diagnosis_id`: Primary key
- `patient_id`: Foreign key to patients
- `diagnosis_name`: Name of diagnosis

**4. Treatment Table**
- `treatment_id`: Primary key
- `patient_id`: Foreign key to patients
- `medicine_name`: Name of medicine
- `dose_time`: Time when dose was administered
- `duration`: Duration of treatment in days

**5. Billing Table**
- `bill_id`: Primary key
- `patient_id`: Foreign key to patients
- `bill_amount`: Total bill amount
- `payment_mode`: cash or credit

### Installation

**Prerequisites:**
- Python 3.9+
- MySQL 8.0+
- pip package manager

**Step 1: Setup Python Environment**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
```

**Step 2: Configure Database**
Create `.env` file in project root:
```env
DATABASE_URL=mysql+mysqlconnector://root:password@127.0.0.1:3306/hospital_analytics
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DB=hospital_analytics
```

**Step 3: Create Database Schema**
```powershell
python setup_database.py
```

**Step 4: Generate Dataset**
```powershell
python dataset-generator/generator.py --rows 100000 --hospitals 5
```

This creates CSV files in `data_output/` folder.

**Step 5: Start API Server**
```powershell
cd backend
uvicorn app.main:app --reload --port 8000
```

Access API documentation at: http://127.0.0.1:8000/docs

### The 7 Required Analytical Queries

**Query 1: Average Patients per Month, Week, and Year**
- Endpoint: `GET /patients/average-admissions?period=monthly`
- Calculates admission trends across different time periods
- Efficient grouping using DATE_FORMAT functions

**Query 2: Hospital Occupancy (Daily/Weekly/Monthly/Yearly)**
- Endpoint: `GET /hospital/occupancy?span=daily&days=30`
- Shows number of patients present in hospital over time
- Uses indexed date range queries for performance

**Query 3: Age-wise Categorization of Patients**
- Endpoint: `GET /patients/age-categories`
- Groups patients into: Child, Adult, Middle Age, Senior
- Uses CASE statements for categorization

**Query 4: Most Consumed Medicine**
- Endpoint: `GET /medicines/most-consumed?top=10`
- Finds top medicines by prescription count
- Includes total patients per medicine

**Query 5: Most Consumed Medicine by Diagnosis**
- Endpoint: `GET /diagnosis/most-consumed-medicine?limit=100`
- Correlates diagnosis with medicine usage
- Uses JOIN with proper indexes

**Query 6: Average Days of Hospitalization**
- Endpoint: `GET /patients/avg-hospital-days`
- Calculates avg/min/max hospital stay duration
- Uses TIMESTAMPDIFF for accurate calculation

**Query 7: Monthly/Yearly Income with Cash/Credit Split**
- Endpoint: `GET /billing/income-summary?period=monthly`
- Shows revenue breakdown by payment mode
- Includes transaction counts and averages

### API Endpoints

#### Data Management
- `POST /generate-dataset` - Generate new dataset
- `POST /load-data` - Load CSV files into database

#### Analytics (All 7 Required Queries)
- `GET /patients/average-admissions` - Query 1
- `GET /hospital/occupancy` - Query 2
- `GET /patients/age-categories` - Query 3
- `GET /medicines/most-consumed` - Query 4
- `GET /diagnosis/most-consumed-medicine` - Query 5
- `GET /patients/avg-hospital-days` - Query 6
- `GET /billing/income-summary` - Query 7

### Query Efficiency Optimizations

**Indexing Strategy:**
- Primary keys on all ID columns
- Foreign key indexes for JOINs
- Date indexes on admission_datetime and discharge_datetime
- Compound index on (hospital_id, admission_datetime)
- Index on medicine_name and diagnosis_name for GROUP BY

**Query Optimizations:**
- Uses DATE_FORMAT for efficient date grouping
- TIMESTAMPDIFF for accurate date calculations
- Proper JOIN conditions with indexed columns
- LIMIT clauses to control result size
- Avoids SELECT * in favor of specific columns

**Database Optimizations:**
- InnoDB engine for transaction support
- UTF8MB4 character set for international names
- Proper foreign key constraints with CASCADE
- Date columns for efficient range queries

### Testing the System

**1. Load Sample Data:**
```powershell
# Generate 100,000 patients
python dataset-generator/generator.py --rows 100000 --hospitals 5

# Load into database via API
curl -X POST "http://localhost:8000/load-data" -H "Content-Type: application/json" -d '{"outdir": "./data_output"}'
```

**2. Test Queries:**
```powershell
# Query 1: Monthly admissions
curl "http://localhost:8000/patients/average-admissions?period=monthly"

# Query 2: Daily occupancy
curl "http://localhost:8000/hospital/occupancy?span=daily&days=30"

# Query 3: Age categories
curl "http://localhost:8000/patients/age-categories"

# Query 4: Top medicines
curl "http://localhost:8000/medicines/most-consumed?top=10"

# Query 5: Medicine by diagnosis
curl "http://localhost:8000/diagnosis/most-consumed-medicine?limit=50"

# Query 6: Average hospital days
curl "http://localhost:8000/patients/avg-hospital-days"

# Query 7: Income summary
curl "http://localhost:8000/billing/income-summary?period=monthly"
```

### Project Structure
```
hospital-analytics-system/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── models/models.py     # SQLAlchemy models
│   │   ├── services/
│   │   │   ├── analytics.py     # All 7 analytical queries
│   │   │   └── loader.py        # Data loading service
│   │   ├── routes/
│   │   │   ├── analytics.py     # Analytics endpoints
│   │   │   └── loader.py        # Data management endpoints
│   │   └── db/session.py        # Database connection
│   └── requirements.txt
├── dataset-generator/
│   └── generator.py             # Dataset generator (100k+ patients)
├── sql/
│   ├── schema_mysql.sql         # Database schema
│   └── analytic_queries.sql     # SQL query examples
├── data_output/                 # Generated CSV files
├── setup_database.py            # Database setup script
├── .env.example                 # Environment variables template
└── README.md
```

### NeuralBits Technologies Contact
- **Company:** NeuralBits Technologies Pvt Ltd
- **Address:** A-320, Eastern Business District, Bhandup(W), Mumbai-400078
- **Phone:** 022-49627958
- **Website:** www.neuralbits.com
- **Email:** neuralbits.assist@gmail.com

---
**Developed for NeuralBits Technologies Python Query Challenge**
