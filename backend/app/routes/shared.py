from urllib.parse import urljoin
from fastapi import Request

def absolute_url(request:Request,path:str)->str:
    return urljoin(str(request.base_url),path)