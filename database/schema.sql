CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS regions (
    region_id SERIAL PRIMARY KEY, name VARCHAR(100) UNIQUE NOT NULL
);
CREATE TABLE IF NOT EXISTS patients (
    patient_id BIGINT PRIMARY KEY, date_of_birth DATE NOT NULL,
    gender VARCHAR(20) NOT NULL, region_id INT REFERENCES regions(region_id),
    insurance VARCHAR(50), chronic_conditions INT DEFAULT 0 CHECK (chronic_conditions >= 0),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS departments (
    department_id SERIAL PRIMARY KEY, name VARCHAR(100) UNIQUE NOT NULL,
    department_type VARCHAR(50), capacity INT CHECK (capacity >= 0)
);
CREATE TABLE IF NOT EXISTS staff (
    staff_id BIGSERIAL PRIMARY KEY, department_id INT REFERENCES departments(department_id),
    role VARCHAR(80) NOT NULL, active BOOLEAN DEFAULT TRUE
);
CREATE TABLE IF NOT EXISTS admissions (
    admission_id BIGINT PRIMARY KEY, patient_id BIGINT NOT NULL REFERENCES patients(patient_id),
    department_id INT REFERENCES departments(department_id), admission_date TIMESTAMPTZ NOT NULL,
    discharge_date TIMESTAMPTZ, emergency BOOLEAN DEFAULT FALSE,
    length_of_stay INT CHECK (length_of_stay >= 0), readmitted_30d BOOLEAN,
    mortality BOOLEAN DEFAULT FALSE, treatment_cost NUMERIC(14,2)
);
CREATE TABLE IF NOT EXISTS appointments (
    appointment_id BIGINT PRIMARY KEY, patient_id BIGINT NOT NULL REFERENCES patients(patient_id),
    department_id INT REFERENCES departments(department_id), appointment_date TIMESTAMPTZ NOT NULL,
    lead_time_days INT, no_show BOOLEAN DEFAULT FALSE, cancelled BOOLEAN DEFAULT FALSE
);
CREATE TABLE IF NOT EXISTS diagnoses (
    diagnosis_id BIGSERIAL PRIMARY KEY, admission_id BIGINT REFERENCES admissions(admission_id),
    icd_code VARCHAR(20), description TEXT NOT NULL, primary_diagnosis BOOLEAN DEFAULT FALSE
);
CREATE TABLE IF NOT EXISTS treatments (
    treatment_id BIGSERIAL PRIMARY KEY, admission_id BIGINT REFERENCES admissions(admission_id),
    name VARCHAR(200) NOT NULL, started_at TIMESTAMPTZ, ended_at TIMESTAMPTZ,
    successful BOOLEAN, cost NUMERIC(14,2)
);
CREATE TABLE IF NOT EXISTS medications (
    medication_id BIGSERIAL PRIMARY KEY, treatment_id BIGINT REFERENCES treatments(treatment_id),
    generic_name VARCHAR(150) NOT NULL, dose VARCHAR(80), frequency VARCHAR(80)
);
CREATE TABLE IF NOT EXISTS beds (
    bed_id BIGSERIAL PRIMARY KEY, department_id INT REFERENCES departments(department_id),
    bed_type VARCHAR(50), status VARCHAR(30) CHECK (status IN ('available','occupied','cleaning','maintenance'))
);
CREATE TABLE IF NOT EXISTS laboratories (
    laboratory_id BIGSERIAL PRIMARY KEY, patient_id BIGINT REFERENCES patients(patient_id),
    admission_id BIGINT REFERENCES admissions(admission_id), test_name VARCHAR(150) NOT NULL,
    result_value NUMERIC, unit VARCHAR(30), abnormal BOOLEAN, collected_at TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_admissions_patient_date ON admissions(patient_id, admission_date);
CREATE INDEX IF NOT EXISTS idx_admissions_department_date ON admissions(department_id, admission_date);
CREATE INDEX IF NOT EXISTS idx_appointments_date_status ON appointments(appointment_date, no_show);
CREATE INDEX IF NOT EXISTS idx_diagnoses_code ON diagnoses(icd_code);

CREATE OR REPLACE VIEW hospital_kpis AS
SELECT date_trunc('month', admission_date) AS month,
       count(*) AS admissions,
       avg(length_of_stay)::numeric(10,2) AS average_los,
       avg(readmitted_30d::int)::numeric(10,4) AS readmission_rate,
       avg(mortality::int)::numeric(10,4) AS mortality_rate
FROM admissions GROUP BY 1;

CREATE OR REPLACE VIEW department_utilisation AS
SELECT d.name AS department, count(a.admission_id) AS admissions,
       avg(a.length_of_stay)::numeric(10,2) AS average_los
FROM departments d LEFT JOIN admissions a USING (department_id) GROUP BY d.name;

CREATE OR REPLACE FUNCTION patient_risk_summary(target_patient BIGINT)
RETURNS TABLE(total_admissions BIGINT, avg_los NUMERIC, readmissions BIGINT, mortality_events BIGINT)
LANGUAGE sql STABLE AS $$
    SELECT count(*), avg(length_of_stay)::numeric,
           count(*) FILTER (WHERE readmitted_30d),
           count(*) FILTER (WHERE mortality)
    FROM admissions WHERE patient_id = target_patient;
$$;

