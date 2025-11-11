# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.upload import router as upload_router

app = FastAPI(title="AI System Impact Analyzer v6 - Prototype")

# Allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(upload_router)

@app.get("/")
def root():
    return {"message": "AI System Impact Analyzer v6 is running 🚀"}
