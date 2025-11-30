from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_get_quiz():
    response = client.get("/api/quiz")
    assert response.status_code == 200
    data = response.json()
    assert "base_form" in data
    assert len(data["options"]) == 4


def test_submit_answer():
    # 先获取一个题目
    q_res = client.get("/api/quiz").json()
    verb_id = q_res["verb_id"]

    # 提交正确答案
    response = client.post("/api/submit", json={"verb_id": verb_id, "is_correct": True})
    assert response.status_code == 200
