-- ============================================================
--  Al Husain Blood Donation Management System
--  Database Schema (PostgreSQL)
--  Run this once against an empty database, e.g.:
--    createdb al_husain_bdms
--    psql -d al_husain_bdms -f database.sql
-- ============================================================

CREATE TABLE IF NOT EXISTS Roles (
    RoleID SERIAL PRIMARY KEY,
    RoleName VARCHAR(30) UNIQUE NOT NULL,
    Permissions TEXT
);

CREATE TABLE IF NOT EXISTS Users (
    UserID SERIAL PRIMARY KEY,
    Name VARCHAR(150) NOT NULL,
    Email VARCHAR(150) UNIQUE NOT NULL,
    Phone VARCHAR(30),
    PasswordHash TEXT NOT NULL,
    RoleID INTEGER NOT NULL REFERENCES Roles(RoleID),
    CreatedAt TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS Donors (
    DonorID SERIAL PRIMARY KEY,
    UserID INTEGER UNIQUE NOT NULL REFERENCES Users(UserID) ON DELETE CASCADE,
    CPR VARCHAR(20) UNIQUE,
    BloodType VARCHAR(10) DEFAULT 'unknown',
    DateOfBirth DATE,
    Gender VARCHAR(10),
    ContactNumber VARCHAR(30),
    PastDonations INTEGER DEFAULT 0,
    LastPeriodDate DATE
);

CREATE TABLE IF NOT EXISTS DonationEvents (
    EventID SERIAL PRIMARY KEY,
    EventDate DATE NOT NULL DEFAULT CURRENT_DATE,
    Location VARCHAR(200) NOT NULL DEFAULT 'Al Husain Campaign Main Hall',
    IsActive BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS Queue (
    QueueID SERIAL PRIMARY KEY,
    QueueNumber INTEGER UNIQUE NOT NULL,
    DonorID INTEGER NOT NULL REFERENCES Donors(DonorID) ON DELETE CASCADE,
    EventID INTEGER NOT NULL REFERENCES DonationEvents(EventID) ON DELETE CASCADE,
    CurrentCheckpoint VARCHAR(50) NOT NULL DEFAULT 'Registration',
    EstimatedWaitTime INTEGER NOT NULL DEFAULT 0,
    CurrentStagePredicted NUMERIC(6,2) NOT NULL DEFAULT 0,
    QueueStatus VARCHAR(20) NOT NULL DEFAULT 'Waiting',
    CreatedAt TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS Attendance (
    AttendanceID SERIAL PRIMARY KEY,
    DonorID INTEGER NOT NULL REFERENCES Donors(DonorID) ON DELETE CASCADE,
    EventID INTEGER NOT NULL REFERENCES DonationEvents(EventID) ON DELETE CASCADE,
    Checkpoint VARCHAR(50) NOT NULL,
    TimeIn TIMESTAMP NOT NULL DEFAULT NOW(),
    TimeOut TIMESTAMP
);

CREATE TABLE IF NOT EXISTS Donations (
    DonationID SERIAL PRIMARY KEY,
    DonorID INTEGER NOT NULL REFERENCES Donors(DonorID) ON DELETE CASCADE,
    EventID INTEGER NOT NULL REFERENCES DonationEvents(EventID) ON DELETE CASCADE,
    DonationStatus VARCHAR(20) NOT NULL DEFAULT 'Completed',
    BloodBagsCollected INTEGER NOT NULL DEFAULT 1,
    DonationTime TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS MedicalRecords (
    RecordID SERIAL PRIMARY KEY,
    DonorID INTEGER NOT NULL REFERENCES Donors(DonorID) ON DELETE CASCADE,
    BloodPressure VARCHAR(20),
    Hemoglobin NUMERIC(4,1),
    Pulse INTEGER,
    Weight NUMERIC(5,1),
    Status VARCHAR(30) NOT NULL DEFAULT 'Pending Check',
    DoctorNotes TEXT,
    EvaluationDate TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS PredictionHistory (
    PredictionID SERIAL PRIMARY KEY,
    QueueID INTEGER NOT NULL REFERENCES Queue(QueueID) ON DELETE CASCADE,
    Checkpoint VARCHAR(50) NOT NULL,
    PredictedWaitTime NUMERIC(6,2),
    ActualWaitTime NUMERIC(6,2),
    PredictionAccuracy NUMERIC(5,2),
    CreatedAt TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_queue_status_checkpoint ON Queue (QueueStatus, CurrentCheckpoint);
CREATE INDEX IF NOT EXISTS idx_attendance_checkpoint ON Attendance (Checkpoint, TimeOut);
CREATE INDEX IF NOT EXISTS idx_users_email ON Users (Email);

-- Seed default roles
INSERT INTO Roles (RoleName, Permissions) VALUES
    ('donor', 'view_own_queue,view_own_history'),
    ('doctor', 'record_medical,view_records'),
    ('volunteer', 'manage_queue,view_stats'),
    ('admin', 'full_access')
ON CONFLICT (RoleName) DO NOTHING;

-- Seed one active donation event so registrations have somewhere to go
INSERT INTO DonationEvents (EventDate, Location, IsActive)
SELECT CURRENT_DATE, 'Al Husain Campaign Main Hall', TRUE
WHERE NOT EXISTS (SELECT 1 FROM DonationEvents WHERE IsActive = TRUE);
