"""StyleForge web API; all image processing is in memory."""
from pathlib import Path
from time import perf_counter
import logging
import math
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse, JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .media import decode_image, png_bytes, MediaError, MAX_BASE64
from .engine import engine, status, EngineUnavailable, EngineBusy

WEB = Path(__file__).resolve().parent.parent / "web"
LOG=logging.getLogger("styleforge")
app=FastAPI(title="StyleForge",version="1.0.0",docs_url=None,redoc_url=None)
app.mount("/assets", StaticFiles(directory=WEB), name="assets")

class SizeLimit:
    """Cap the actual streamed request, including chunked bodies."""
    def __init__(self, app, maximum=24*1024*1024):
        self.app=app
        self.maximum=maximum
    async def __call__(self, scope, receive, send):
        if scope["type"]!="http" or scope["method"]!="POST":
            return await self.app(scope,receive,send)
        chunks=[]
        total=0
        while True:
            message=await receive()
            if message["type"]=="http.disconnect":
                return
            data=message.get("body",b"")
            total+=len(data)
            if total>self.maximum:
                return await JSONResponse({"detail":"Request exceeds the 24 MB limit."},status_code=413)(scope,receive,send)
            chunks.append(data)
            if not message.get("more_body",False):
                break
        body=b"".join(chunks)
        delivered=False
        async def replay():
            nonlocal delivered
            if not delivered:
                delivered=True
                return {"type":"http.request","body":body,"more_body":False}
            return await receive()
        await self.app(scope,replay,send)

app.add_middleware(SizeLimit)

@app.exception_handler(RequestValidationError)
async def clean_validation(request, exc):
    # Never return raw base64 uploads or user-controlled inputs in validation errors.
    return JSONResponse({"detail":"Invalid request fields. Check images, intensity and resolution."},status_code=422)


class Payload(BaseModel):
    content: str = Field(max_length=MAX_BASE64)
    style: str = Field(max_length=MAX_BASE64)
    strength: float = Field(default=0.85, ge=0, le=1)
    max_edge: int = Field(default=512)

@app.middleware("http")
async def security(request: Request, call_next):
    if request.method=="POST":
        if request.headers.get("x-styleforge")!="1":
            return JSONResponse({"detail":"Invalid request."},status_code=403)
        try:
            length=int(request.headers.get("content-length","0"))
        except ValueError:
            return JSONResponse({"detail":"Invalid request length."},status_code=400)
        if length>24*1024*1024:
            return JSONResponse({"detail":"Request exceeds the 24 MB limit."},status_code=413)
    response=await call_next(request)
    response.headers["X-Content-Type-Options"]="nosniff"
    response.headers["X-Frame-Options"]="DENY"
    response.headers["Referrer-Policy"]="no-referrer"
    response.headers["Content-Security-Policy"]="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' blob: data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"]="no-store"
    return response

@app.get("/",include_in_schema=False)
def home():
    return FileResponse(WEB/"index.html")

@app.get("/health")
def health():
    return {"status":"ok"}

@app.get("/api/status")
def readiness():
    return status()

@app.post("/api/transfer",responses={200:{"content":{"image/png":{}}}})
def transfer(payload:Payload):
    if not math.isfinite(payload.strength):
        raise HTTPException(422,"Style strength must be finite.")
    if payload.max_edge not in {256,384,512,768}:
        raise HTTPException(422,"Choose 256, 384, 512 or 768 pixels.")
    try:
        content=decode_image(payload.content)
        style=decode_image(payload.style)
        start=perf_counter()
        result,mode,device=engine.render(content,style,payload.strength,payload.max_edge)
        elapsed=round((perf_counter()-start)*1000)
        return Response(png_bytes(result),media_type="image/png",headers={
            "X-Render-Ms":str(elapsed),"X-Render-Mode":mode,"X-Device":device,
            "X-Output-Width":str(result.width),"X-Output-Height":str(result.height),
            "Content-Disposition":'inline; filename="styleforge.png"'
        })
    except MediaError as exc:
        raise HTTPException(400,str(exc))
    except EngineUnavailable as exc:
        raise HTTPException(503,str(exc))
    except EngineBusy as exc:
        raise HTTPException(409,str(exc))
    except Exception:
        LOG.exception("Style rendering failed")
        raise HTTPException(500,"Rendering failed. Try a smaller size or CPU device.")
