from fastapi import FastAPI

app = FastAPI()

@app.get("/hello")
def hello_world():
    return {"message": "Hello World"}



from fastapi import APIRouter, HTTPException
from app.services.item_service import dynamic_upsert

router = APIRouter()


@router.put("/upsert/{model_name}")
def upsert_data(model_name: str, payload: dict):

    try:

        records = payload.get("data", [])

        dynamic_upsert(model_name, records)

        return {
            "status": True,
            "message": "Upsert completed successfully"
        }

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )