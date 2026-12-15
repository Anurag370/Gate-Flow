from fastapi import FastAPI, HTTPException

app = FastAPI(
    title="GateFlow User Service",
    version="1.0.0"
)

users = [
    {"id": 1, "name": "Alex", "email": "alex@example.com"},
    {"id": 2, "name": "Sam", "email": "sam@example.com"},
]


@app.get("/")
async def root():
    return {"service": "User Service", "status": "running"}


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "user-service"}


@app.get("/users")
async def get_users():
    return {"users": users}


@app.get("/users/{user_id}")
async def get_user(user_id: int):
    for user in users:
        if user["id"] == user_id:
            return user

    raise HTTPException(
        status_code=404,
        detail="User not found"
    )
