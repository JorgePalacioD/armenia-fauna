import pytest


@pytest.mark.asyncio
async def test_mvp_flow(client):
    # 1) Bootstrap admin
    r = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "admin@armenia.gov.co",
            "full_name": "Admin Alcaldía",
            "role": "admin_alcaldia",
            "is_active": True,
            "password": "secret123",
        },
    )
    assert r.status_code == 201, r.text

    # 2) Login
    r = await client.post(
        "/api/v1/auth/login",
        data={"username": "admin@armenia.gov.co", "password": "secret123"},
    )
    assert r.status_code == 200, r.text
    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3) Create animal
    r = await client.post(
        "/api/v1/animals/",
        json={
            "code": "CAN-0001",
            "species": "canino",
            "breed": "Mestizo",
            "sex": "macho",
            "estimated_age_months": 24,
            "color_marks": "Negro con manchas blancas",
            "health_status": "sano",
            "situation": "en_centro_bienestar",
            "vulnerability_level": "media",
            "temperament": "docil",
            "latitude": 4.5339,
            "longitude": -75.6811,
            "neighborhood": "Centro",
            "comuna": "Comuna 1",
        },
        headers=headers,
    )
    assert r.status_code == 201, r.text
    animal = r.json()
    animal_id = animal["id"]

    # 4) Register vaccination
    r = await client.post(
        f"/api/v1/health/animals/{animal_id}/vaccinations",
        json={
            "vaccine_type": "Rabia",
            "lot": "L-2026-01",
            "applied_at": "2026-01-10",
            "next_due_at": "2026-12-20",
            "veterinarian": "Dra. Pérez",
        },
        headers=headers,
    )
    assert r.status_code == 201, r.text

    # 5) Vaccine alerts
    r = await client.get("/api/v1/health/alerts/vaccinations?days_ahead=30", headers=headers)
    assert r.status_code == 200, r.text
    alerts = r.json()
    assert len(alerts) == 1
    assert alerts[0]["animal_code"] == "CAN-0001"

    # 6) Create adopter and adoption request
    r = await client.post(
        "/api/v1/adoptions/adopters",
        json={
            "full_name": "Laura Gómez",
            "document_id": "1094000111",
            "phone": "3001234567",
            "email": "laura@example.com",
            "address": "Barrio La Fachada",
            "housing_type": "casa",
            "responsible_commitment": True,
        },
        headers=headers,
    )
    assert r.status_code == 201, r.text
    adopter_id = r.json()["id"]

    r = await client.post(
        "/api/v1/adoptions/requests",
        json={"animal_id": animal_id, "adopter_id": adopter_id},
        headers=headers,
    )
    assert r.status_code == 201, r.text

    # 7) KPIs
    r = await client.get("/api/v1/reports/kpis", headers=headers)
    assert r.status_code == 200, r.text
    kpis = r.json()
    assert kpis["total_animals"] == 1
    assert kpis["vaccinated_animals"] == 1
