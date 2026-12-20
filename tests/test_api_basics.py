import json
import unittest
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models
from app.core.config import settings
from app.core.database import Base, get_db
from app.main import app
from app.modules.chatbot.client import ChatbotClient
from app.modules.chatbot.router import get_chatbot_service
from app.modules.chatbot.service import ChatbotService
from app.modules.client_expediteur.models import ClientExpediteur
from app.modules.colis.models import Colis
from app.modules.destinataire.models import Destinataire
from app.modules.zone.models import Zone


class ApiBasicsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = create_engine(
            "sqlite+pysqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(self.engine)
        self.session_factory = sessionmaker(
            bind=self.engine,
            autoflush=False,
            autocommit=False,
        )

        def override_get_db():
            db = self.session_factory()
            try:
                yield db
            finally:
                db.close()

        app.dependency_overrides[get_db] = override_get_db
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.client.close()
        app.dependency_overrides.clear()
        Base.metadata.drop_all(self.engine)
        self.engine.dispose()

    def test_root_returns_hello_message(self) -> None:
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"message": "Hello from YouExpress API"})

    def test_colis_search_matches_description_and_destination(self) -> None:
        with self.session_factory() as db:
            zone = Zone(nom="Recherche", code_postal="9000")
            expediteur = ClientExpediteur(
                nom="Expediteur",
                prenom="Test",
                email="sender@example.test",
                telephone="0102030405",
                adresse="Rue 1",
            )
            destinataire = Destinataire(
                nom="Destinataire",
                prenom="Test",
                email="recipient@example.test",
                telephone="0504030201",
                adresse="Rue 2",
            )
            db.add_all([zone, expediteur, destinataire])
            db.flush()
            db.add(
                Colis(
                    description="Fragile package",
                    poids=1.5,
                    ville_destination="Casablanca",
                    client_expediteur_id=expediteur.id,
                    destinataire_id=destinataire.id,
                    zone_id=zone.id,
                )
            )
            db.commit()

        description_result = self.client.get(
            "/colis",
            params={"search": "fragile"},
        )
        destination_result = self.client.get(
            "/colis",
            params={"search": "CASABLANCA"},
        )
        missing_result = self.client.get(
            "/colis",
            params={"search": "absent"},
        )

        self.assertEqual(description_result.json()["total"], 1)
        self.assertEqual(destination_result.json()["total"], 1)
        self.assertEqual(missing_result.json()["total"], 0)

    def test_swagger_and_openapi_include_all_api_modules(self) -> None:
        docs_response = self.client.get("/docs")
        openapi_response = self.client.get("/openapi.json")

        self.assertEqual(docs_response.status_code, 200)
        self.assertEqual(openapi_response.status_code, 200)
        paths = openapi_response.json()["paths"]
        self.assertIn("/zones", paths)
        self.assertIn("/clients-expediteurs", paths)
        self.assertIn("/destinataires", paths)
        self.assertIn("/livreurs", paths)
        self.assertIn("/colis", paths)
        self.assertIn("/colis/{colis_id}/affectation", paths)
        self.assertIn("/historique-statuts", paths)
        self.assertIn("/chatbot/chat", paths)
        self.assertIn("503", paths["/chatbot/chat"]["post"]["responses"])

    def test_swagger_delivery_workflow_and_history(self) -> None:
        zone_response = self.client.post(
            "/zones",
            json={"nom": "Zone test", "code_postal": "20000"},
        )
        self.assertEqual(zone_response.status_code, 201)
        zone_id = zone_response.json()["id"]

        sender_response = self.client.post(
            "/clients-expediteurs",
            json={
                "nom": "Sender",
                "prenom": "Test",
                "email": "sender@test.example",
                "telephone": "0600000001",
                "adresse": "Adresse expéditeur",
            },
        )
        recipient_response = self.client.post(
            "/destinataires",
            json={
                "nom": "Recipient",
                "prenom": "Test",
                "email": "recipient@test.example",
                "telephone": "0600000002",
                "adresse": "Adresse destinataire",
            },
        )
        self.assertEqual(sender_response.status_code, 201)
        self.assertEqual(recipient_response.status_code, 201)

        courier_response = self.client.post(
            "/livreurs",
            json={
                "nom": "Courier",
                "prenom": "Test",
                "telephone": "0600000003",
                "vehicule": "Moto",
                "zone_id": zone_id,
            },
        )
        self.assertEqual(courier_response.status_code, 201)

        parcel_response = self.client.post(
            "/colis",
            json={
                "description": "Colis de test",
                "poids": 2.5,
                "ville_destination": "Casablanca",
                "client_expediteur_id": sender_response.json()["id"],
                "destinataire_id": recipient_response.json()["id"],
                "zone_id": zone_id,
            },
        )
        self.assertEqual(parcel_response.status_code, 201)
        parcel_id = parcel_response.json()["id"]
        self.assertEqual(parcel_response.json()["statut"], "CREE")

        assignment_response = self.client.put(
            f"/colis/{parcel_id}/affectation",
            json={"livreur_id": courier_response.json()["id"]},
        )
        self.assertEqual(assignment_response.status_code, 200)

        status_response = self.client.patch(
            f"/colis/{parcel_id}/statut",
            json={"statut": "COLLECTE"},
        )
        self.assertEqual(status_response.status_code, 200)
        self.assertEqual(status_response.json()["statut"], "COLLECTE")

        history_response = self.client.get(
            "/historique-statuts",
            params={"colis_id": parcel_id},
        )
        history = history_response.json()
        self.assertEqual(history["total"], 2)
        self.assertEqual(
            {item["nouveau_statut"] for item in history["items"]},
            {"CREE", "COLLECTE"},
        )

        invalid_transition = self.client.patch(
            f"/colis/{parcel_id}/statut",
            json={"statut": "LIVRE"},
        )
        self.assertEqual(invalid_transition.status_code, 409)

    def test_chatbot_uses_vllm_openai_compatible_api(self) -> None:
        async def vllm_handler(request: httpx.Request) -> httpx.Response:
            self.assertEqual(
                request.url.path,
                "/v1/chat/completions",
            )
            self.assertEqual(
                request.headers["Authorization"],
                "Bearer test-vllm-key",
            )
            self.assertEqual(
                json.loads(request.content),
                {
                    "model": "youexpress-lora",
                    "messages": [
                        {"role": "user", "content": "Que signifie EN_TRANSIT ?"}
                    ],
                    "max_tokens": 64,
                    "temperature": 0.2,
                },
            )
            return httpx.Response(
                200,
                json={
                    "choices": [
                        {"message": {"content": "Le colis est en transit."}}
                    ]
                },
            )

        service = ChatbotService(
            ChatbotClient(transport=httpx.MockTransport(vllm_handler))
        )
        app.dependency_overrides[get_chatbot_service] = lambda: service
        with (
            patch.object(
                settings,
                "chatbot_api_url",
                "http://vllm.test/v1/chat/completions",
            ),
            patch.object(settings, "chatbot_api_key", SecretStr("test-vllm-key")),
            patch.object(settings, "chatbot_model", "youexpress-lora"),
            patch.object(settings, "chatbot_max_new_tokens", 64),
        ):
            response = self.client.post(
                "/chatbot/chat",
                json={"message": "Que signifie EN_TRANSIT ?"},
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"answer": "Le colis est en transit."})

    def test_chatbot_returns_service_unavailable_when_vllm_url_missing(self) -> None:
        with patch.object(settings, "chatbot_api_url", ""):
            response = self.client.post(
                "/chatbot/chat",
                json={"message": "Question test"},
            )

        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.json()["error"]["code"],
            "CHATBOT_NOT_CONFIGURED",
        )

