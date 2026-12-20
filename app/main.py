from fastapi import FastAPI

import app.models
from app.core.handlers import register_exception_handlers
from app.core.logging import configure_logging
from app.modules.client_expediteur.router import router as client_expediteur_router
from app.modules.chatbot.router import router as chatbot_router
from app.modules.colis.router import router as colis_router
from app.modules.destinataire.router import router as destinataire_router
from app.modules.historique_statut.router import router as historique_statut_router
from app.modules.livreur.router import router as livreur_router
from app.modules.zone.router import router as zone_router


configure_logging()

app = FastAPI(
    title="YouExpress API",
    description=(
        "API REST de gestion logistique YouExpress. "
        "Utilisez les endpoints dans Swagger UI pour créer les données "
        "de référence, gérer les colis et suivre leur historique."
    ),
    version="1.0.0",
)


@app.get("/", tags=["Accueil"])
def read_root() -> dict[str, str]:
    return {"message": "Hello from YouExpress API"}


register_exception_handlers(app)
app.include_router(client_expediteur_router)
app.include_router(chatbot_router)
app.include_router(colis_router)
app.include_router(destinataire_router)
app.include_router(historique_statut_router)
app.include_router(livreur_router)
app.include_router(zone_router)