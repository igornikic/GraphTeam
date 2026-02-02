from fastapi import APIRouter

router = APIRouter()

@router.get("/connection")
def test():
    return {"status": "running"}
