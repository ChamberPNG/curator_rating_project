from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_full_rating_workflow():
    # 1. Создаём куратора
    curator_resp = client.post(
        "/curators",
        json={
            "full_name": "Петров Пётр Петрович",
            "department": "Кафедра программной инженерии",
            "group_name": "ПИ-101"
        },
    )
    assert curator_resp.status_code == 200
    curator_id = curator_resp.json()["id"]

    # 2. Создаём критерий оценки (10 баллов * вес 2.0 = 20 баллов)
    criterion_resp = client.post(
        "/criteria",
        json={
            "title": "Победа группы в олимпиаде",
            "base_points": 10.0,
            "weight": 2.0
        },
    )
    assert criterion_resp.status_code == 200
    criterion_id = criterion_resp.json()["id"]

    # 3. Отправляем активность (по умолчанию статус pending)
    activity_resp = client.post(
        "/activities",
        json={
            "curator_id": curator_id,
            "criterion_id": criterion_id,
            "description": "1 место в хакатоне"
        },
    )
    assert activity_resp.status_code == 200
    activity_id = activity_resp.json()["id"]

    # 4. Подтверждаем активность
    approve_resp = client.patch(
        f"/activities/{activity_id}/status",
        json={"status": "approved"},
    )
    assert approve_resp.status_code == 200
    assert approve_resp.json()["status"] == "approved"

    # 5. Проверяем, что в рейтинге начислилось 20.0 баллов
    rating_resp = client.get("/rating")
    assert rating_resp.status_code == 200
    target = next(item for item in rating_resp.json() if item["curator_id"] == curator_id)
    assert target["total_score"] == 20.0
    assert target["approved_activities"] == 1