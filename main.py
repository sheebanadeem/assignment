# main.py
import logging
import traceback
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pymongo.errors import DuplicateKeyError

from models import CreateOrgRequest
from auth import hash_password, create_access_token
from db import create_org_collection, get_master_db

# logging config
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("org_app")

app = FastAPI(title="Wedding Assignment API")


@app.on_event("startup")
def startup_event():
    # Ensure collection exists and create unique index on email
    coll = create_org_collection()
    # create unique index on email to prevent duplicates
    try:
        coll.create_index("email", unique=True)
    except Exception:
        logger.exception("Could not create index on email")


@app.get("/")
def root():
    return {"status": "ok"}


@app.post("/org/create")
def create_organization(req: CreateOrgRequest):
    """
    Create an organization with an admin email + hashed password.
    Returns access token and stored org data (without password).
    """
    try:
        coll = create_org_collection()

        # hash password (bcrypt_sha256 via auth.hash_password)
        hashed = hash_password(req.password)

        doc = {
            "organization_name": req.organization_name,
            "email": req.email,
            "password": hashed,
            "created_at": __import__("datetime").datetime.utcnow(),
        }

        # insert into mongo
        res = coll.insert_one(doc)

        # generate a simple access token with org id and email
        token = create_access_token({"org_id": str(res.inserted_id), "email": req.email})

        return JSONResponse(
            status_code=201,
            content={
                "message": "Organization created",
                "organization_id": str(res.inserted_id),
                "email": req.email,
                "access_token": token,
            },
        )

    except DuplicateKeyError:
        raise HTTPException(status_code=400, detail="Email already in use")
    except Exception as e:
        # log full traceback to container logs so docker compose logs shows it
        tb = traceback.format_exc()
        logger.error("Unhandled exception in /org/create:\n%s", tb)
        # return generic 500 (avoid leaking internals to client)
        raise HTTPException(status_code=500, detail="Internal Server Error")
