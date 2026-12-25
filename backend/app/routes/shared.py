from typing import Any
from urllib.parse import urljoin
from fastapi import Request
from app.models import Address
from app.schemas import ErrorDetail
def error(description: str) -> dict[str, type[ErrorDetail] | str]:
    return {"model": ErrorDetail, "description": description}
NOT_SIGNED_IN = {
    401: error("No Authorization header, or a token that is unknown or has expired")
}
NO_CART = {404: error("No cart with that X-Cart-Token")}
def absolute_url(request:Request,path:str)->str:
    return urljoin(str(request.base_url),path)

def address_to_dict(address: Address) -> dict:
    return {
        "id": address.id,
        "kind": "billing" if address.is_billing else "shipping",
        "recipient_name": address.recipient_name,
        "street": address.street,
        "city": address.city,
        "postal_code": address.postal_code,
        "country": address.country,
    }