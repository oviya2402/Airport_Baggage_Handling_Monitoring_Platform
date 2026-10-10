from fastapi import FastAPI, Depends
from Backend.database import engine, SessionLocal
from Backend.auth import get_current_user
from sqlalchemy import text

app = FastAPI(
    title="Airport Baggage Handling Monitoring Platform"
)


@app.get("/health")
def health_check():
    return {
        "success": True,
        "data": {
            "status": "running"
        },
        "message": "Backend is working"
    }


@app.get("/api/database-test")
def database_test():
    try:
        with engine.connect():
            return {
                "success": True,
                "data": {
                    "database": "connected"
                },
                "message": "MySQL database connection is working"
            }
    except Exception as e:
        return {
            "success": False,
            "data": None,
            "message": str(e)
        }


@app.get("/api/baggage")
def get_baggage(current_user=Depends(get_current_user)):
    db = SessionLocal()

    try:
        result = db.execute(text("""
            SELECT
                b.id,
                b.baggage_tag,
                p.name AS passenger_name,
                f.flight_number,
                f.destination,
                b.weight,
                b.current_status
            FROM baggage b
            JOIN passengers p ON b.passenger_id = p.id
            JOIN flights f ON b.flight_id = f.id
        """))

        baggage_list = []

        for row in result:
            baggage_list.append({
                "id": row.id,
                "baggage_tag": row.baggage_tag,
                "passenger_name": row.passenger_name,
                "flight_number": row.flight_number,
                "destination": row.destination,
                "weight": float(row.weight) if row.weight else None,
                "status": row.current_status
            })

        return {
            "success": True,
            "data": baggage_list,
            "message": "Baggage records retrieved successfully"
        }

    except Exception as e:
        return {
            "success": False,
            "data": None,
            "message": str(e)
        }

    finally:
        db.close()
from fastapi import Body


@app.post("/api/baggage")
def add_baggage(
    current_user=Depends(get_current_user),
    baggage_tag: str = Body(...),
    passenger_id: int = Body(...),
    flight_id: int = Body(...),
    weight: float = Body(...),
    current_status: str = Body(...)
):
    db = SessionLocal()

    try:
        query = text("""
            INSERT INTO baggage
            (baggage_tag, passenger_id, flight_id, weight, current_status)
            VALUES
            (:baggage_tag, :passenger_id, :flight_id, :weight, :current_status)
        """)

        db.execute(
            query,
            {
                "baggage_tag": baggage_tag,
                "passenger_id": passenger_id,
                "flight_id": flight_id,
                "weight": weight,
                "current_status": current_status
            }
        )

        db.commit()

        return {
            "success": True,
            "data": {
                "baggage_tag": baggage_tag
            },
            "message": "Baggage registered successfully"
        }

    except Exception as e:
        db.rollback()

        return {
            "success": False,
            "data": None,
            "message": str(e)
        }

    finally:
        db.close()
from fastapi import Body
@app.put("/api/baggage/{baggage_id}/status")
def update_baggage_status(
    baggage_id: int,
    new_status: str = Body(...),
current_user=Depends(get_current_user)
):
    db = SessionLocal()

    try:
        # Get current status
        result = db.execute(
            text("""
                SELECT current_status
                FROM baggage
                WHERE id = :baggage_id
            """),
            {"baggage_id": baggage_id}
        )

        row = result.fetchone()

        if not row:
            return {
                "success": False,
                "data": None,
                "message": "Baggage not found"
            }

        old_status = row.current_status

        # Update baggage status
        db.execute(
            text("""
                UPDATE baggage
                SET current_status = :new_status
                WHERE id = :baggage_id
            """),
            {
                "new_status": new_status,
                "baggage_id": baggage_id
            }
        )

        # Save status history
        db.execute(
            text("""
                INSERT INTO baggage_status_history
                (baggage_id, old_status, new_status)
                VALUES
                (:baggage_id, :old_status, :new_status)
            """),
            {
                "baggage_id": baggage_id,
                "old_status": old_status,
                "new_status": new_status
            }
        )

        # Create alert for delayed or missing baggage
        if new_status in ["Delayed", "Missing"]:
            db.execute(
                text("""
                    INSERT INTO alerts
                    (baggage_id, alert_type, message, alert_status)
                    VALUES
                    (:baggage_id, :alert_type, :message, 'Open')
                """),
                {
                    "baggage_id": baggage_id,
                    "alert_type": new_status,
                    "message": f"Baggage {baggage_id} is {new_status}"
                }
            )

        db.commit()

        return {
            "success": True,
            "data": {
                "baggage_id": baggage_id,
                "old_status": old_status,
                "new_status": new_status
            },
            "message": "Baggage status updated successfully"
        }

    except Exception as e:
        db.rollback()

        return {
            "success": False,
            "data": None,
            "message": str(e)
        }

    finally:
        db.close()
@app.get("/api/baggage/{baggage_id}/history")
def get_baggage_history(
    baggage_id: int,
    current_user=Depends(get_current_user)
):
    db = SessionLocal()

    try:
        result = db.execute(
            text("""
                SELECT
                    id,
                    baggage_id,
                    old_status,
                    new_status,
                    changed_at
                FROM baggage_status_history
                WHERE baggage_id = :baggage_id
                ORDER BY changed_at ASC
            """),
            {"baggage_id": baggage_id}
        )

        history = []

        for row in result:
            history.append({
                "id": row.id,
                "baggage_id": row.baggage_id,
                "old_status": row.old_status,
                "new_status": row.new_status,
                "changed_at": str(row.changed_at)
            })

        return {
            "success": True,
            "data": history,
            "message": "Baggage status history retrieved successfully"
        }

    except Exception as e:
        return {
            "success": False,
            "data": None,
            "message": str(e)
        }

    finally:
        db.close()
@app.get("/api/alerts")
def get_alerts(current_user=Depends(get_current_user)):
    db = SessionLocal()

    try:
        result = db.execute(
            text("""
                SELECT
                    a.id,
                    a.baggage_id,
                    b.baggage_tag,
                    a.alert_type,
                    a.message,
                    a.alert_status,
                    a.created_at
                FROM alerts a
                JOIN baggage b ON a.baggage_id = b.id
                ORDER BY a.created_at DESC
            """)
        )

        alerts = []

        for row in result:
            alerts.append({
                "id": row.id,
                "baggage_id": row.baggage_id,
                "baggage_tag": row.baggage_tag,
                "alert_type": row.alert_type,
                "message": row.message,
                "alert_status": row.alert_status,
                "created_at": str(row.created_at)
            })

        return {
            "success": True,
            "data": alerts,
            "message": "Alerts retrieved successfully"
        }

    except Exception as e:
        return {
            "success": False,
            "data": None,
            "message": str(e)
        }

    finally:
        db.close()
from Backend.auth import verify_password, create_token


@app.post("/api/auth/login")
def login(
    username: str = Body(...),
    password: str = Body(...)
):
    db = SessionLocal()

    try:
        result = db.execute(
            text("""
                SELECT id, username, password_hash, role
                FROM users
                WHERE username = :username
            """),
            {"username": username}
        )

        user = result.fetchone()

        if not user:
            return {
                "success": False,
                "data": None,
                "message": "Invalid username or password"
            }

        if not verify_password(password, user.password_hash):
            return {
                "success": False,
                "data": None,
                "message": "Invalid username or password"
            }

        token = create_token(user.username, user.role)

        return {
            "success": True,
            "data": {
                "username": user.username,
                "role": user.role,
                "token": token
            },
            "message": "Login successful"
        }

    except Exception as e:
        return {
            "success": False,
            "data": None,
            "message": str(e)
        }

    finally:
        db.close()