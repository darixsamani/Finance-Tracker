from fastapi import FastAPI

app = FastAPI(title="Finance Tracker API")

@app.get("/")
async def root():
    return {"message": "Welcome to the Finance Tracker API!"}