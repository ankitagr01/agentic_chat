import logging
from urllib import response

from fastapi import FastAPI, UploadFile, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel
from agent import research_agent


app = FastAPI(title="Research agent")
logger = logging.getLogger(__name__)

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
    question = body.request.strip()
    logger.info(f"Received research request: {question}")
    if not question:
       raise ValueError("The 'request' field is required and cannot be empty.")
    
    # Call the research agent and stream the response back to the frontend

    async def stream_response():
        try:
            async for chunk in research_agent(question):
                yield chunk
        except Exception as e:
            logger.error(f"Error while processing research request: {e}")
            yield f"Error: {str(e)}"
    
    return StreamingResponse(content=stream_response(), media_type="text/plain")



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
