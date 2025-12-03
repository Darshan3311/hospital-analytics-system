-- schema_mysql.sql
-- MySQL Schema for Hospital Analytics System (optimized for analytics)

SET default_storage_engine=INNODB;

CREATE DATABASE IF NOT EXISTS hospital_analytics CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci;
USE hospital_analytics;

-- Hospitals table
DROP TABLE IF EXISTS hospitals;
CREATE TABLE hospitals (
  hospital_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
  hospital_name VARCHAR(255) NOT NULL,
  PRIMARY KEY (hospital_id)
) ENGINE=InnoDB;

-- Patients table
DROP TABLE IF EXISTS patients;
CREATE TABLE patients (
  patient_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  hospital_id INT UNSIGNED NOT NULL,
  patient_name VARCHAR(255) NOT NULL,
  dob DATE NOT NULL,
  admission_datetime DATETIME NOT NULL,
  discharge_datetime DATETIME NOT NULL,
  PRIMARY KEY (patient_id),
  KEY idx_hospital (hospital_id),
  KEY idx_admission (admission_datetime),
  KEY idx_discharge (discharge_datetime),
  FOREIGN KEY (hospital_id) REFERENCES hospitals(hospital_id) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- Diagnoses table
DROP TABLE IF EXISTS diagnoses;
CREATE TABLE diagnoses (
  diagnosis_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  patient_id BIGINT UNSIGNED NOT NULL,
  diagnosis_name VARCHAR(255) NOT NULL,
  PRIMARY KEY (diagnosis_id),
  KEY idx_patient (patient_id),
  KEY idx_diagnosis_name (diagnosis_name),
  CONSTRAINT fk_diag_patient FOREIGN KEY (patient_id) REFERENCES patients(patient_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- Treatments table
DROP TABLE IF EXISTS treatments;
CREATE TABLE treatments (
  treatment_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  patient_id BIGINT UNSIGNED NOT NULL,
  medicine_name VARCHAR(255) NOT NULL,
  dose_time DATETIME NOT NULL,
  duration INT NOT NULL COMMENT 'Duration in days',
  PRIMARY KEY (treatment_id),
  KEY idx_treat_patient (patient_id),
  KEY idx_medicine (medicine_name),
  CONSTRAINT fk_treatment_patient FOREIGN KEY (patient_id) REFERENCES patients(patient_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- Billing table
DROP TABLE IF EXISTS billing;
CREATE TABLE billing (
  bill_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  patient_id BIGINT UNSIGNED NOT NULL,
  bill_amount DECIMAL(12,2) NOT NULL,
  payment_mode ENUM('cash','credit') NOT NULL DEFAULT 'cash',
  PRIMARY KEY (bill_id),
  KEY idx_billing_patient (patient_id),
  KEY idx_payment_mode (payment_mode),
  CONSTRAINT fk_billing_patient FOREIGN KEY (patient_id) REFERENCES patients(patient_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE INDEX idx_hosp_admit ON patients (hospital_id, admission_datetime);

COMMIT;
