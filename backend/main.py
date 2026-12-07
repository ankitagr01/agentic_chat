from fastapi import FastAPI, UploadFile, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel

app = FastAPI(title="Research agent")

class ResearchInput(BaseModel):
    request: str


app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_headers=["Content-Type"],
        allow_methods=["POST"])


@app.post('/api/research')
async def research(body: ResearchInput):
    """
    Handle research requests, stream the answer
    """
    if not body.request:
        return JSONResponse(content={"error": "Request field is required."}, status_code=400)
    
    dummy_response = "This is a dummy response."

    
    return StreamingResponse(content=dummy_response)



@app.post("/api/sources")
async def sources(files: list[UploadFile] = None):
    """
    Handle sources requests.
    """
    if not files:
        return JSONResponse(content={"error": "Sources field is required."}, status_code=400)

    uploaded_files = []
    for source in files:
        # Process each source file as needed
        content = await source.read()
        print(f"Received source file: {source.filename}, Size: {len(content)} bytes")
        uploaded_files.append({"name": source.filename, "size": len(content)})

    return {"uploaded": uploaded_files}
