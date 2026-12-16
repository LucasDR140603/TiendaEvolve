import hashlib
import json
import os
import sys
import time
import uuid
from contextvars import ContextVar
import logging

SERVICE_NAME="shop-api"
ENVIRONMENT=os.environ.get("ENVIRONMENT","development")
LOG_LEVEL=os.environ.get("LOG_LEVEL","INFO")

current_request_id:ContextVar[str]=ContextVar("current_request_id",default="")

class EcsFormatter(logging.Formatter):
    def format(self,record:logging.LogRecord)->str:
        event={
            "@timestamp":time.strftime("%Y-%m-%dT%H:%M:%S",time.gmtime(record.created))
            + f".{int(record.msecs):03d}Z",
            "log.level":record.levelname.lower(),
            "log.logger":record.name,
            "message":record.getMessage(),
            "service.name":SERVICE_NAME,
            "service.environment":ENVIRONMENT
        }
        request_id=current_request_id.get()
        if request_id:
            event["trace.id"]=request_id
        for key,value in record.__dict__.items():
            if key not in _RESERVED and not key.startswith("_"):
                event[key]=value
        if record.exc_info and record.exc_info[0] is not None:
            event["error.stack_trace"]=self.formatException(record.exc_info)
            event["error.type"]=record.exc_info[0].__name__
        return json.dumps(event,ensure_ascii=False,default=str)

_RESERVED=set(
    logging.LogRecord("",0,"",0,"",None,None).__dict__
) | {"message","asctime","taskName"}

def configure_logging()->None:
    handler=logging.StreamHandler(sys.stdout)
    handler.setFormatter(EcsFormatter())
    
    root=logging.getLogger()
    root.handlers=[handler]
    root.setLevel(LOG_LEVEL)
    
    logging.getLogger("uvicorn.access").handlers=[]
    logging.getLogger("uvicorn.access").propagate=False
    for name in ("uvicorn","uvicorn.error"):
        logging.getLogger(name).handlers=[]
        logging.getLogger(name).propagate=True

log=logging.getLogger("shop")

def fingerprint(secret:str)->str:
    return hashlib.sha256(secret.encode()).hexdigest()[:12]

async def log_requests(request,call_next):
    request_id=request.headers.get("x-request-id") or uuid.uuid4().hex[:16]
    current_request_id.set(request_id)
    started=time.perf_counter()
    
    try:
        response=await call_next(request)
    except Exception:
        log.exception(
            "request failed",
            extra={
                "http.request.method":request.method,
                "url.path":request.url.path,
                "event.duration_ms":round((time.perf_counter()-started))
            },
        )
        raise
    
    duration_ms=round((time.perf_counter()-started)*1000,1)
    log.info(
        f"{request.method} {request.url.path} {response.status_code}",
        extra={
            "http.request.method":request.method,
            "url.path":request.url.path,
            "http.response.status_code":response.status_code,
            "event.duration_ms":duration_ms
        }
    )
    response.headers["X-Request-Id"]=request_id
    return response