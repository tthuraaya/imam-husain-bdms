import datetime
import os
from typing import Optional

import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr

from auth import hash_password, verify_password, create_access_token, get_current_user, require_roles
from ai_estimator import wait_time_ai, STAGE_ORDER

app = FastAPI(title="Al Husain BDMS API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_CONFIG = dict(
    host=os.environ.get("BDMS_DB_HOST", "localhost"),
    database=os.environ.get("BDMS_DB_NAME", "al_husain_bdms"),
    user=os.environ.get("BDMS_DB_USER", "postgres"),
    password=os.environ.get("BDMS_DB_PASSWORD", ""),
    port=os.environ.get("BDMS_DB_PORT", "5432"),
)

STAFF_SEED_PASSWORD = "ChangeMe123!"

# ----------------------------------------------------------------------------
# Request / response models
# ----------------------------------------------------------------------------
class DeferralRequest(BaseModel):
    reason: str

class MedicalRecordRequest(BaseModel):
    queue_number: int
    blood_pressure: str
    hemoglobin: float
    pulse: int
    weight: float
    eligibility_status: str
    notes: Optional[str] = ""

class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str
    phone: str
    dob: str
    gender: str
    cpr: Optional[str] = None
    blood_type: Optional[str] = "unknown"
    past_donations: Optional[int] = 0
    period_date: Optional[str] = None

class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# ----------------------------------------------------------------------------
# DB / startup helpers
# ----------------------------------------------------------------------------
def get_db_connection():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        print(f"Database Connection Failed: {e}")
        raise HTTPException(status_code=500, detail="Database Connection Error")


def ensure_schema():
    """Applies database.sql automatically on first run so the app works out of the box."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT to_regclass('public.roles');")
        exists = cursor.fetchone()[0]
        if not exists:
            schema_path = os.path.join(os.path.dirname(__file__), "database.sql")
            with open(schema_path, "r") as f:
                cursor.execute(f.read())
            conn.commit()
            print("Database schema created from database.sql")
    except Exception as e:
        conn.rollback()
        print(f"Schema check/creation failed: {e}")
    finally:
        cursor.close()
        conn.close()


def ensure_seed_accounts():
    """Creates one default doctor, volunteer and admin account if none exist yet,
    so the system is usable immediately after setup."""
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    try:
        seed_accounts = [
            ("Duty Doctor", "doctor@alhusain.org", "doctor"),
            ("Duty Volunteer", "volunteer@alhusain.org", "volunteer"),
            ("Campaign Admin", "admin@alhusain.org", "admin"),
        ]
        for name, email, role_name in seed_accounts:
            cursor.execute("SELECT UserID FROM Users WHERE Email = %s;", (email,))
            if cursor.fetchone():
                continue
            cursor.execute("SELECT RoleID FROM Roles WHERE RoleName = %s;", (role_name,))
            role_row = cursor.fetchone()
            if not role_row:
                continue
            cursor.execute(
                "INSERT INTO Users (Name, Email, PasswordHash, RoleID) VALUES (%s, %s, %s, %s);",
                (name, email, hash_password(STAFF_SEED_PASSWORD), role_row["roleid"]),
            )
            print(f"Seeded {role_name} account -> {email} / {STAFF_SEED_PASSWORD}")
        conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"Seed account creation failed: {e}")
    finally:
        cursor.close()
        conn.close()


@app.on_event("startup")
def on_startup():
    ensure_schema()
    ensure_seed_accounts()
    try:
        conn = get_db_connection()
        wait_time_ai.train(conn)
        conn.close()
        print("AI wait-time model trained on startup")
    except Exception as e:
        print(f"AI model training skipped: {e}")


def get_active_event_id(cursor) -> int:
    cursor.execute("SELECT EventID FROM DonationEvents WHERE IsActive = TRUE ORDER BY EventID DESC LIMIT 1;")
    row = cursor.fetchone()
    if row:
        return row["eventid"]
    cursor.execute("INSERT INTO DonationEvents (EventDate, Location, IsActive) VALUES (CURRENT_DATE, 'Al Husain Campaign Main Hall', TRUE) RETURNING EventID;")
    row = cursor.fetchone()
    return row["eventid"]


def count_donors_ahead(cursor, checkpoint: str, event_id: int, queue_number: int) -> int:
    cursor.execute("""
        SELECT COUNT(*) AS cnt FROM Queue
        WHERE CurrentCheckpoint = %s AND EventID = %s
          AND QueueStatus IN ('Waiting', 'Active') AND QueueNumber < %s;
    """, (checkpoint, event_id, queue_number))
    return cursor.fetchone()["cnt"]


def next_queue_number(cursor) -> int:
    cursor.execute("SELECT COALESCE(MAX(QueueNumber), 99) + 1 AS next_num FROM Queue;")
    return cursor.fetchone()["next_num"]


def recompute_stage_estimates(cursor, checkpoint: str, event_id: int):
    """Recomputes live wait-time estimates for everyone currently waiting at a
    checkpoint -- this is what keeps estimates fresh as the queue changes."""
    cursor.execute("""
        SELECT QueueID FROM Queue
        WHERE CurrentCheckpoint = %s AND EventID = %s AND QueueStatus IN ('Waiting', 'Active')
        ORDER BY QueueNumber ASC;
    """, (checkpoint, event_id))
    rows = cursor.fetchall()
    hour_now = datetime.datetime.now().hour
    for position, row in enumerate(rows):
        prediction = wait_time_ai.predict_total_wait(checkpoint, position, hour_now)
        stage_duration = prediction["breakdown"][0]["minutes"] if prediction["breakdown"] else 0
        cursor.execute(
            "UPDATE Queue SET EstimatedWaitTime = %s, CurrentStagePredicted = %s WHERE QueueID = %s;",
            (prediction["total_minutes"], stage_duration, row["queueid"]),
        )


def _log_prediction_accuracy(cursor, queue_id: int, checkpoint: str, predicted_minutes: float, time_in: datetime.datetime):
    now = datetime.datetime.now()
    actual_minutes = max((now - time_in).total_seconds() / 60.0, 0.1)
    predicted_minutes = predicted_minutes or 0.1
    accuracy = 100 - min(100, abs(predicted_minutes - actual_minutes) / max(actual_minutes, 0.5) * 100)
    cursor.execute("""
        INSERT INTO PredictionHistory (QueueID, Checkpoint, PredictedWaitTime, ActualWaitTime, PredictionAccuracy)
        VALUES (%s, %s, %s, %s, %s);
    """, (queue_id, checkpoint, round(predicted_minutes, 2), round(actual_minutes, 2), round(accuracy, 2)))


def _advance_queue_internal(conn, cursor, queue_number: int):
    cursor.execute("""
        SELECT QueueID, DonorID, EventID, CurrentCheckpoint, CurrentStagePredicted
        FROM Queue WHERE QueueNumber = %s AND QueueStatus != 'Completed';
    """, (queue_number,))
    record = cursor.fetchone()
    if not record:
        raise HTTPException(status_code=404, detail="Active ticket number not found")

    queue_id = record["queueid"]
    donor_id = record["donorid"]
    event_id = record["eventid"]
    current_stage = record["currentcheckpoint"]
    predicted = float(record["currentstagepredicted"] or 0)

    cursor.execute("""
        UPDATE Attendance SET TimeOut = NOW()
        WHERE DonorID = %s AND Checkpoint = %s AND TimeOut IS NULL
        RETURNING TimeIn;
    """, (donor_id, current_stage))
    attendance_row = cursor.fetchone()
    if attendance_row:
        _log_prediction_accuracy(cursor, queue_id, current_stage, predicted, attendance_row["timein"])

    if current_stage not in STAGE_ORDER:
        raise HTTPException(status_code=400, detail="Unknown checkpoint stage")

    idx = STAGE_ORDER.index(current_stage)
    if idx == len(STAGE_ORDER) - 1:
        # Final stage complete -> donation successfully finished
        cursor.execute("UPDATE Queue SET QueueStatus = 'Completed', EstimatedWaitTime = 0 WHERE QueueNumber = %s;", (queue_number,))
        cursor.execute("""
            INSERT INTO Donations (DonorID, EventID, DonationStatus, BloodBagsCollected)
            VALUES (%s, %s, 'Completed', 1);
        """, (donor_id, event_id))
    else:
        next_stage = STAGE_ORDER[idx + 1]
        wait_time_ai.train(conn)
        donors_ahead = count_donors_ahead(cursor, next_stage, event_id, queue_number)
        hour_now = datetime.datetime.now().hour
        prediction = wait_time_ai.predict_total_wait(next_stage, donors_ahead, hour_now)
        stage_duration = prediction["breakdown"][0]["minutes"] if prediction["breakdown"] else 0

        cursor.execute("""
            UPDATE Queue SET CurrentCheckpoint = %s, EstimatedWaitTime = %s, CurrentStagePredicted = %s
            WHERE QueueNumber = %s;
        """, (next_stage, prediction["total_minutes"], stage_duration, queue_number))
        cursor.execute("""
            INSERT INTO Attendance (DonorID, EventID, Checkpoint, TimeIn) VALUES (%s, %s, %s, NOW());
        """, (donor_id, event_id, next_stage))

    recompute_stage_estimates(cursor, current_stage, event_id)


def _defer_queue_internal(conn, cursor, queue_number: int, reason: str):
    cursor.execute("""
        SELECT QueueID, DonorID, EventID, CurrentCheckpoint, CurrentStagePredicted
        FROM Queue WHERE QueueNumber = %s AND QueueStatus NOT IN ('Completed', 'Deferred');
    """, (queue_number,))
    record = cursor.fetchone()
    if not record:
        raise HTTPException(status_code=404, detail="Active ticket number not found")

    queue_id = record["queueid"]
    donor_id = record["donorid"]
    event_id = record["eventid"]
    current_stage = record["currentcheckpoint"]
    predicted = float(record["currentstagepredicted"] or 0)

    cursor.execute("""
        UPDATE Attendance SET TimeOut = NOW()
        WHERE DonorID = %s AND Checkpoint = %s AND TimeOut IS NULL
        RETURNING TimeIn;
    """, (donor_id, current_stage))
    attendance_row = cursor.fetchone()
    if attendance_row:
        _log_prediction_accuracy(cursor, queue_id, current_stage, predicted, attendance_row["timein"])

    cursor.execute("UPDATE Queue SET QueueStatus = 'Deferred', EstimatedWaitTime = 0 WHERE QueueNumber = %s;", (queue_number,))
    recompute_stage_estimates(cursor, current_stage, event_id)


# ----------------------------------------------------------------------------
# Root
# ----------------------------------------------------------------------------
@app.get("/")
def root():
    return {"message": "Al Husain Blood Donation Management System API is Live"}


# ----------------------------------------------------------------------------
# AUTH
# ----------------------------------------------------------------------------
@app.post("/api/auth/register")
def register_donor(data: RegisterRequest):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cursor.execute("SELECT UserID FROM Users WHERE Email = %s;", (data.email,))
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="An account with this email already exists.")

        if data.cpr:
            cursor.execute("SELECT DonorID FROM Donors WHERE CPR = %s;", (data.cpr,))
            if cursor.fetchone():
                raise HTTPException(status_code=400, detail="An account with this CPR / ID number already exists.")

        cursor.execute("SELECT RoleID FROM Roles WHERE RoleName = 'donor';")
        role_row = cursor.fetchone()
        if not role_row:
            raise HTTPException(status_code=500, detail="Donor role missing from database. Re-run database.sql.")

        cursor.execute("""
            INSERT INTO Users (Name, Email, Phone, PasswordHash, RoleID)
            VALUES (%s, %s, %s, %s, %s) RETURNING UserID;
        """, (data.name, data.email, data.phone, hash_password(data.password), role_row["roleid"]))
        user_id = cursor.fetchone()["userid"]

        cursor.execute("""
            INSERT INTO Donors (UserID, CPR, BloodType, DateOfBirth, Gender, ContactNumber, PastDonations, LastPeriodDate)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING DonorID;
        """, (user_id, data.cpr or None, data.blood_type or "unknown", data.dob, data.gender, data.phone,
              data.past_donations or 0, data.period_date or None))
        donor_id = cursor.fetchone()["donorid"]

        event_id = get_active_event_id(cursor)
        queue_number = next_queue_number(cursor)
        donors_ahead = count_donors_ahead(cursor, "Registration", event_id, queue_number)
        hour_now = datetime.datetime.now().hour
        wait_time_ai.train(conn)
        prediction = wait_time_ai.predict_total_wait("Registration", donors_ahead, hour_now)
        stage_duration = prediction["breakdown"][0]["minutes"] if prediction["breakdown"] else 0

        cursor.execute("""
            INSERT INTO Queue (QueueNumber, DonorID, EventID, CurrentCheckpoint, EstimatedWaitTime, QueueStatus, CurrentStagePredicted)
            VALUES (%s, %s, %s, 'Registration', %s, 'Waiting', %s);
        """, (queue_number, donor_id, event_id, prediction["total_minutes"], stage_duration))
        cursor.execute("""
            INSERT INTO Attendance (DonorID, EventID, Checkpoint, TimeIn) VALUES (%s, %s, 'Registration', NOW());
        """, (donor_id, event_id))

        conn.commit()
        token = create_access_token(user_id, data.name, data.email, "donor")
        return {
            "status": "success",
            "token": token,
            "role": "donor",
            "name": data.name,
            "queue_number": queue_number,
            "estimated_wait_time": prediction["total_minutes"],
        }
    except HTTPException:
        conn.rollback()
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()


@app.post("/api/auth/login")
def login(data: LoginRequest):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cursor.execute("""
            SELECT u.UserID, u.Name, u.Email, u.PasswordHash, r.RoleName
            FROM Users u JOIN Roles r ON u.RoleID = r.RoleID
            WHERE u.Email = %s;
        """, (data.email,))
        user = cursor.fetchone()
        if not user or not verify_password(data.password, user["passwordhash"]):
            raise HTTPException(status_code=401, detail="Invalid email or password.")

        token = create_access_token(user["userid"], user["name"], user["email"], user["rolename"])
        response = {"status": "success", "token": token, "role": user["rolename"], "name": user["name"]}

        if user["rolename"] == "donor":
            cursor.execute("""
                SELECT q.QueueNumber FROM Queue q
                JOIN Donors d ON q.DonorID = d.DonorID
                WHERE d.UserID = %s AND q.QueueStatus IN ('Waiting', 'Active')
                ORDER BY q.QueueID DESC LIMIT 1;
            """, (user["userid"],))
            ticket = cursor.fetchone()
            if ticket:
                response["queue_number"] = ticket["queuenumber"]
        return response
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()


@app.get("/api/auth/me")
def get_me(current_user: dict = Depends(get_current_user)):
    return current_user


# ----------------------------------------------------------------------------
# DONOR
# ----------------------------------------------------------------------------
@app.get("/api/public/queue-board")
def get_public_queue_board():
    """No-auth endpoint powering the waiting-room display screen (queue_board.html)."""
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    query = """
        SELECT q.QueueNumber, q.CurrentCheckpoint, q.EstimatedWaitTime
        FROM Queue q
        WHERE q.QueueStatus = 'Waiting' OR q.QueueStatus = 'Active'
        ORDER BY q.QueueNumber ASC;
    """
    cursor.execute(query)
    board_data = cursor.fetchall()
    cursor.close()
    conn.close()
    return board_data


@app.get("/api/donor/track/{queue_number}")
def track_donor_status(queue_number: int):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    query = """
        SELECT q.QueueNumber, u.Name as DonorName, q.CurrentCheckpoint, q.EstimatedWaitTime, q.QueueStatus
        FROM Queue q
        JOIN Donors d ON q.DonorID = d.DonorID
        JOIN Users u ON d.UserID = u.UserID
        WHERE q.QueueNumber = %s;
    """
    cursor.execute(query, (queue_number,))
    donor_status = cursor.fetchone()
    cursor.close()
    conn.close()
    if not donor_status:
        raise HTTPException(status_code=404, detail="Active ticket number not found")
    return donor_status


@app.get("/api/donor/my-ticket")
def get_my_ticket(current_user: dict = Depends(require_roles(["donor"]))):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cursor.execute("""
            SELECT q.QueueNumber FROM Queue q
            JOIN Donors d ON q.DonorID = d.DonorID
            WHERE d.UserID = %s AND q.QueueStatus IN ('Waiting', 'Active')
            ORDER BY q.QueueID DESC LIMIT 1;
        """, (current_user["user_id"],))
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="No active queue ticket found for this account.")
        return {"queue_number": row["queuenumber"]}
    finally:
        cursor.close()
        conn.close()


@app.get("/api/donor/history")
def get_donor_history(current_user: dict = Depends(require_roles(["donor"]))):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cursor.execute("""
            SELECT don.DonationTime, e.Location, don.DonationStatus
            FROM Donations don
            JOIN Donors d ON don.DonorID = d.DonorID
            JOIN DonationEvents e ON don.EventID = e.EventID
            WHERE d.UserID = %s
            ORDER BY don.DonationTime DESC;
        """, (current_user["user_id"],))
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


# ----------------------------------------------------------------------------
# AI ESTIMATION (transparency endpoint)
# ----------------------------------------------------------------------------
@app.get("/api/ai/estimate/{queue_number}")
def get_ai_estimate(queue_number: int):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cursor.execute("""
            SELECT CurrentCheckpoint, EventID FROM Queue
            WHERE QueueNumber = %s AND QueueStatus IN ('Waiting', 'Active');
        """, (queue_number,))
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Active ticket number not found")
        donors_ahead = count_donors_ahead(cursor, row["currentcheckpoint"], row["eventid"], queue_number)
        wait_time_ai.train(conn)
        hour_now = datetime.datetime.now().hour
        prediction = wait_time_ai.predict_total_wait(row["currentcheckpoint"], donors_ahead, hour_now)
        prediction["donors_ahead"] = donors_ahead
        return prediction
    finally:
        cursor.close()
        conn.close()


# ----------------------------------------------------------------------------
# VOLUNTEER
# ----------------------------------------------------------------------------
@app.get("/api/volunteer/stats")
def get_campaign_statistics(current_user: dict = Depends(require_roles(["volunteer", "admin"]))):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cursor.execute("SELECT COUNT(*) as total_donated FROM Queue WHERE QueueStatus = 'Completed';")
        donated = cursor.fetchone()['total_donated'] or 0
        cursor.execute("SELECT COUNT(*) as total_signed_up FROM Donors;")
        signed_up = cursor.fetchone()['total_signed_up'] or 0
        cursor.execute("SELECT COUNT(*) as total_failed FROM Queue WHERE QueueStatus = 'Deferred' OR QueueStatus = 'Rejected';")
        failed = cursor.fetchone()['total_failed'] or 0
        cursor.execute("SELECT COUNT(*) as total_active FROM Queue WHERE QueueStatus = 'Waiting' OR QueueStatus = 'Active';")
        active = cursor.fetchone()['total_active'] or 0
        return {"blood_donated": donated, "people_signed_up": signed_up, "failed_screenings": failed, "currently_waiting": active}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()


@app.get("/api/volunteer/queue")
def get_volunteer_queue(current_user: dict = Depends(require_roles(["volunteer", "admin"]))):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    query = """
        SELECT q.QueueNumber, u.Name as DonorName, q.CurrentCheckpoint, q.EstimatedWaitTime
        FROM Queue q
        JOIN Donors d ON q.DonorID = d.DonorID
        JOIN Users u ON d.UserID = u.UserID
        WHERE q.QueueStatus = 'Waiting' OR q.QueueStatus = 'Active'
        ORDER BY q.QueueNumber ASC;
    """
    cursor.execute(query)
    queue_data = cursor.fetchall()
    cursor.close()
    conn.close()
    return queue_data


@app.put("/api/volunteer/advance/{queue_number}")
def advance_donor_checkpoint(queue_number: int, current_user: dict = Depends(require_roles(["volunteer", "admin"]))):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    try:
        _advance_queue_internal(conn, cursor, queue_number)
        conn.commit()
        return {"status": "success"}
    except HTTPException:
        conn.rollback()
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()


@app.put("/api/volunteer/defer/{queue_number}")
def defer_donor(queue_number: int, data: DeferralRequest, current_user: dict = Depends(require_roles(["volunteer", "admin"]))):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    try:
        _defer_queue_internal(conn, cursor, queue_number, data.reason)
        conn.commit()
        return {"status": "success"}
    except HTTPException:
        conn.rollback()
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()


@app.get("/api/volunteer/search")
def search_donors(query: str, current_user: dict = Depends(require_roles(["volunteer", "admin"]))):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    sql = """
        SELECT q.QueueNumber, u.Name as DonorName, q.CurrentCheckpoint, q.EstimatedWaitTime, d.CPR, u.Phone
        FROM Queue q
        JOIN Donors d ON q.DonorID = d.DonorID
        JOIN Users u ON d.UserID = u.UserID
        WHERE u.Name ILIKE %s OR d.CPR ILIKE %s OR u.Phone ILIKE %s
        ORDER BY q.QueueNumber DESC LIMIT 5;
    """
    search_val = f"%{query}%"
    cursor.execute(sql, (search_val, search_val, search_val))
    results = cursor.fetchall()
    cursor.close()
    conn.close()
    return results


# ----------------------------------------------------------------------------
# DOCTOR
# ----------------------------------------------------------------------------
@app.post("/api/doctor/evaluate")
def evaluate_donor_vitals(record: MedicalRecordRequest, current_user: dict = Depends(require_roles(["doctor", "admin"]))):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cursor.execute("SELECT DonorID FROM Queue WHERE QueueNumber = %s;", (record.queue_number,))
        queue_row = cursor.fetchone()
        if not queue_row:
            raise HTTPException(status_code=404, detail="Queue number reference not found")
        donor_id = queue_row['donorid']

        insert_query = """
            INSERT INTO MedicalRecords (DonorID, BloodPressure, Hemoglobin, Pulse, Weight, Status, DoctorNotes)
            VALUES (%s, %s, %s, %s, %s, %s, %s);
        """
        cursor.execute(insert_query, (
            donor_id, record.blood_pressure, record.hemoglobin,
            record.pulse, record.weight, record.eligibility_status, record.notes
        ))

        if record.eligibility_status == "Eligible":
            _advance_queue_internal(conn, cursor, record.queue_number)
        elif record.eligibility_status == "Deferred":
            _defer_queue_internal(conn, cursor, record.queue_number, record.notes or "Failed medical screening")
        # "Pending Check" (initial vitals-only form) intentionally does not move the queue.

        conn.commit()
        return {"status": "success", "message": "Evaluation processed cleanly."}
    except HTTPException:
        conn.rollback()
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()


@app.get("/api/doctor/records")
def get_historical_evaluation_records(current_user: dict = Depends(require_roles(["doctor", "admin"]))):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    query = """
        SELECT m.RecordID, u.Name as DonorName, m.Hemoglobin, m.Status as EligibilityStatus, m.EvaluationDate
        FROM MedicalRecords m
        JOIN Donors d ON m.DonorID = d.DonorID
        JOIN Users u ON d.UserID = u.UserID
        WHERE m.Hemoglobin > 0
        ORDER BY m.EvaluationDate DESC LIMIT 20;
    """
    try:
        cursor.execute(query)
        return cursor.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()


# ----------------------------------------------------------------------------
# ANALYTICS / CHARTS
# ----------------------------------------------------------------------------
@app.get("/api/analytics/charts")
def get_chart_analytics_matrix(current_user: dict = Depends(require_roles(["volunteer", "doctor", "admin"]))):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cursor.execute("SELECT Status, COUNT(*) as outcome_count FROM MedicalRecords WHERE Status IN ('Eligible','Deferred') GROUP BY Status;")
        eligibility_rows = cursor.fetchall()

        cursor.execute("""
            SELECT DonationTime::date as record_date, COUNT(*) as units_count
            FROM Donations
            GROUP BY record_date
            ORDER BY record_date ASC LIMIT 7;
        """)
        timeline_rows = cursor.fetchall()

        cursor.execute("""
            SELECT CreatedAt::date as record_date, ROUND(AVG(PredictionAccuracy)::numeric, 1) as avg_accuracy
            FROM PredictionHistory
            GROUP BY record_date
            ORDER BY record_date ASC LIMIT 7;
        """)
        accuracy_rows = cursor.fetchall()

        return {"eligibility": eligibility_rows, "timeline": timeline_rows, "ai_accuracy": accuracy_rows}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()
