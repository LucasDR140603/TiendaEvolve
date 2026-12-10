from fastapi import FastAPI

app:FastAPI=FastAPI()

@app.get('/')
async def get():
    return 'Backend running'