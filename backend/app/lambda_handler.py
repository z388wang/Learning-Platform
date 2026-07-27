from mangum import Mangum

from app.main import app

# Lambda entrypoint. Mangum translates Function URL events into ASGI calls,
# taking the place of uvicorn in production. Local dev still runs uvicorn.
handler = Mangum(app, lifespan="off")
