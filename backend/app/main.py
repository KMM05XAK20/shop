from fastapi import FastAPI

app = FastAPI(title="Нова-Орто", docs_url="/api/docs", openapi_url="/api/openapi.json")


@app.get("/api/health")
async def health():
    return {"ok": True}