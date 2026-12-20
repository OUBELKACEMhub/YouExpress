from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db


DbSession = Annotated[Session, Depends(get_db)]



# dependencies.py hiya fichier fin kandiro les fonctions li kayhtajhom  plusieurs endpoints ou plusieurs modules.

# Objectif : is avoid repeat the code (DRP :don't repeat the code !!)
# just the  fonctions who  have  rôle of  Dependency Injection in  FastAPI