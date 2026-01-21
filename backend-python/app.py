import os
from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from brain import ScriptProcessor
import uvicorn

app = FastAPI(title="Subtext.AI API")
processor = ScriptProcessor()

class CoachRequest(BaseModel):
    character_name: str
    question: str

@app.get("/")
def health_check():
    return {"status": "Subtext.AI Architect is Online"}

@app.post("/ingest")
async def ingest_script(script: UploadFile = File(...)):
    try:
        # Read entire stream into memory first to avoid 'Stream Ended' errors
        content = await script.read()
        
        # Process the bytes
        result = processor.ingest_script_from_bytes(content, script.filename)
        
        return {"message": f"Successfully ingested {result['chunks']} chunks."}
    except Exception as e:
        print(f"ERROR: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

class CoachRequest(BaseModel):
    question: str

@app.post("/coach")
def get_guidance(req: CoachRequest):
    try:
        # Calling processor without character_name
        guidance = processor.get_coach_response(req.question)
        return {
            "question": req.question,
            "guidance": guidance
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/reset")
async def reset_script():
    return processor.reset_memory()

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)