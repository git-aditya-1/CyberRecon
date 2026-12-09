import json
def test_health(client): assert client.get("/api/health").get_json()["status"]=="ok"
def test_rejects_external_target(client): assert client.post("/api/assessments",json={"target":"https://example.com"}).status_code==400
def test_fixture_assessment_persists_and_reports(client):
    response=client.post("/api/assessments",json={"target":"http://127.0.0.1:5055","mode":"fixture"});assert response.status_code==201;item=response.get_json();assert item["status"]=="completed" and item["findings"];assert client.get("/api/assessments").get_json()["assessments"][0]["id"]==item["id"]
    for fmt in ("json","html"): assert client.get(f"/api/assessments/{item['id']}/reports/{fmt}").status_code==200
    assert json.loads(client.get(f"/api/assessments/{item['id']}/reports/json").data)["id"]==item["id"]
def test_structured_errors(client): assert client.post("/api/assessments",data="bad",content_type="text/plain").status_code==400;assert client.get("/api/assessments/999").status_code==404
