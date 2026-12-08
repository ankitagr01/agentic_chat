import hashlib
import logging
from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from agent import research_agent
from sources import split_source
from embeddings import embed_texts
from vector_store import vector_store

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

app = FastAPI(title="Research agent")

# Pydantic check for API input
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
       raise HTTPException(status_code=400, detail="Request field is required.")
    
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
async def sources(files: list[UploadFile]):
    """
    Handle sources requests.
    """

    uploaded_files, chunks, new_hashes = [], [], []

    for file in files:
        content = await file.read()
        logger.info(f"Received source file: {file.filename}, Size: {len(content)} bytes")
        uploaded_files.append({"name": file.filename, "size": len(content), "type": file.content_type or ""})

        file_hash = hashlib.sha256(content).hexdigest()
        if file_hash in vector_store.file_hashes or file_hash in new_hashes:
            logger.info(f"Duplicate file detected: {file.filename}, skipping.")
            continue  # skip duplicate files
        
        try:
            text_content = content.decode("utf-8")
        except UnicodeDecodeError:
            logger.error(f"Failed to decode file {file.filename} as UTF-8.")
            raise HTTPException(status_code=400, detail=f"File {file.filename} is not a valid UTF-8 text file.")

        chunks += split_source(file.filename, text_content)
        new_hashes.append(file_hash)


    if chunks:
        try:
            vectors = await embed_texts([chunk.content for chunk in chunks], input_type="RETRIEVAL_DOCUMENT")
        except Exception as e:
            logger.error(f"Error during embedding: {e}")
            raise HTTPException(status_code=500, detail="Failed to embed document chunks.")

        vector_store.add_vectors(vectors, chunks)

    vector_store.file_hashes.update(new_hashes)

    logger.info(f"Processed {len(uploaded_files)} files, added {len(chunks)} new chunks to the vector store.")
    return {"uploaded": uploaded_files}