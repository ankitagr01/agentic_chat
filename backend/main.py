from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel

app = FastAPI(title="Research agent")

class ResearchInput(BaseModel):
    request: str

class SourcesInput(BaseModel):
    sources: list[str]


app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_headers=["Content-Type"],
        allow_methods=["POST"])


@app.post('/api/research')
async def research(request: ResearchInput):
    """
    Handle research requests, stream the answer
    """
    dummy_response = "This is a dummy response."
    
    return StreamingResponse(content=dummy_response)



@app.post("/api/sources")
async def sources(request: SourcesInput):
    """
    Handle sources requests.
    """
    
    return {"message": "Sources request received", "request": request}