from fastapi import FastAPI, Request, BackgroundTasks
from sse_starlette.sse import EventSourceResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from agents.orchestrator import Orchestrator
from data.database import init_db, reset_db, fetch_all
from data.models import WorkflowState
import os
import redis
import json
import asyncio
from dotenv import load_dotenv

load_dotenv()

redis_client = None
try:
    redis_client = redis.Redis(host='localhost', port=6379, db=0)
    redis_client.ping()
    print("✅ Redis connected.")
except Exception:
    redis_client = None
    print("⚠️  Redis unavailable — using in-memory queue for SSE streaming.")

# Fallback in-memory queue for live updates when Redis is not available
fallback_queue: asyncio.Queue = asyncio.Queue()
# Store event loop reference at startup so background threads can post to the queue
_main_loop: asyncio.AbstractEventLoop | None = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global _main_loop
    _main_loop = asyncio.get_event_loop()
    init_db()
    print("✅ Synapse AI database initialized.")
    yield
    print("🛑 Synapse AI shutting down.")

app = FastAPI(title="Synapse AI — Autonomous Enterprise Engine", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/reset-db")
def reset_database():
    reset_db()
    return {"message": "Database reset to original anomaly state."}

def _push_to_queue(msg: dict):
    """Thread-safe push to the async fallback queue using the stored main event loop."""
    if _main_loop and _main_loop.is_running():
        _main_loop.call_soon_threadsafe(fallback_queue.put_nowait, msg)

def run_agent_cycle(api_key: str):
    # Drain any stale messages from a previous run
    while not fallback_queue.empty():
        try:
            fallback_queue.get_nowait()
        except Exception:
            break

    orc = Orchestrator(api_key=api_key)

    # Override publisher to use in-memory queue when Redis is unavailable
    if not redis_client:
        def memory_publish(state, step_name, details):
            msg = {
                "run_id": state.get("run_id"),
                "step": step_name,
                "details": details,
                "status": state.get("status"),
            }
            _push_to_queue(msg)
        orc._publish_update = memory_publish

    try:
        return orc.run_full_cycle()
    except Exception as e:
        msg = {"step": "ERROR", "details": str(e), "status": "FAILED"}
        if redis_client:
            redis_client.publish("synapse_live", json.dumps(msg))
        else:
            _push_to_queue(msg)

@app.post("/api/orchestrate")
async def run_orchestrator(request: Request):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        api_key = request.headers.get("X-API-KEY")
    
    if not api_key:
        api_key = "dummy" 
        
    return run_agent_cycle(api_key)

@app.post("/api/simulate-failure")
def simulate_failure(request: Request):
    api_key = os.getenv("OPENAI_API_KEY") or request.headers.get("X-API-KEY", "dummy")
    orc = Orchestrator(api_key=api_key)
    return orc.simulate_failure()

@app.get("/api/data")
def get_data():
    return {
        "vendors": fetch_all("vendors"),
        "expenses": fetch_all("expenses"),
        "sales": fetch_all("sales"),
        "audit_logs": fetch_all("audit_logs")
    }

@app.get("/api/stream")
async def event_stream(request: Request):
    async def event_generator():
        if redis_client:
            pubsub = redis_client.pubsub()
            pubsub.subscribe('synapse_live')
            while True:
                if await request.is_disconnected():
                    break
                message = pubsub.get_message(ignore_subscribe_messages=True)
                if message:
                    data = message['data'].decode('utf-8')
                    yield {"data": data}
                    if "Workflow complete" in data or "FAILED" in data:
                         break
                await asyncio.sleep(0.1)
        else:
            # use memory queue
            while True:
                if await request.is_disconnected():
                    break
                try:
                    msg = await asyncio.wait_for(fallback_queue.get(), timeout=1.0)
                    yield {"data": json.dumps(msg)}
                    details = msg.get("details", "")
                    if "Workflow complete" in details or msg.get("status") == "FAILED":
                        break
                except asyncio.TimeoutError:
                    pass
            
    return EventSourceResponse(event_generator())

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
