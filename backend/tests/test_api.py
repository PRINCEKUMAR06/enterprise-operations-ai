import os
os.environ.setdefault("DATABASE_URL", "sqlite:///./test_ops.db")
os.environ.setdefault("JWT_SECRET", "unit-test-secret-that-is-not-for-production")

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine, SessionLocal
from app.models import User
from app.security import hash_password, create_access_token

client = TestClient(app)

def setup_module():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    db.add(User(email="engineer@example.com", password_hash=hash_password("StrongTestPassword1!"), role="engineer"))
    db.add(User(email="admin@example.com", password_hash=hash_password("StrongAdminPassword1!"), role="admin"))
    db.commit()
    db.close()

def test_health_endpoint():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_registration_defaults_to_viewer():
    response = client.post("/api/auth/register", json={"email": "new-viewer@example.com", "password": "LongEnoughPassword123!"})
    assert response.status_code == 201
    assert response.json()["role"] == "viewer"

def test_work_item_requires_engineer_or_admin():
    viewer = client.post("/api/auth/register", json={"email": "viewer2@example.com", "password": "LongEnoughPassword123!"}).json()
    viewer_token = create_access_token(viewer["id"], "viewer")
    denied = client.post("/api/work-items", headers={"Authorization": f"Bearer {viewer_token}"}, json={"title": "Disk alert", "description": "Disk utilisation exceeded the warning threshold", "severity": "high"})
    assert denied.status_code == 403

def test_engineer_can_create_item_and_admin_can_decide_proposal():
    db = SessionLocal()
    engineer = next(u for u in db.query(User).all() if u.email == "engineer@example.com")
    admin = next(u for u in db.query(User).all() if u.email == "admin@example.com")
    engineer_token = create_access_token(engineer.id, "engineer")
    admin_token = create_access_token(admin.id, "admin")
    db.close()
    created = client.post("/api/work-items", headers={"Authorization": f"Bearer {engineer_token}"}, json={"title": "Service latency increase", "description": "API latency increased after the latest deployment", "severity": "high"})
    assert created.status_code == 201
    item_id = created.json()["id"]
    proposal = client.post(f"/api/agent/proposals?work_item_id={item_id}", headers={"Authorization": f"Bearer {engineer_token}"})
    assert proposal.status_code == 201
    assert proposal.json()["status"] == "pending"
    decision = client.post(f"/api/agent/proposals/{proposal.json()['id']}/decision", headers={"Authorization": f"Bearer {admin_token}"}, json={"decision": "approved", "note": "Reviewed for the demo"})
    assert decision.status_code == 200
    assert decision.json()["status"] == "approved"
