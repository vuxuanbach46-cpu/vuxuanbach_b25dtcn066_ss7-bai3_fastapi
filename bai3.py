from datetime import datetime

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI()


products_db = [
    {"id": 101, "name": "Bàn phím cơ", "stock": 5, "price": 1200000.0},
    {"id": 102, "name": "Chuột Gaming", "stock": 2, "price": 600000.0},
]
orders_db = []


# cls thông tin đơn hàng
class OrderCreate(BaseModel):
    product_id: int
    quantity: int


# respoint chung
def api_response(statusCode: int, message: str, data=None, error=None, path: str = ""):
    return JSONResponse(
        status_code=statusCode,
        content={
            "statusCode": statusCode,
            "message": message,
            "data": data,
            "error": error,
            "path": path,
            "timestamp": datetime.now().isoformat(),
        },
    )


@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):
    return api_response(
        statusCode=exc.status_code,
        message="Failed",
        error=exc.detail,
        path=request.url.path,
    )


# Tạo order mới
@app.post("/orders")
def create_product(new_order: OrderCreate, request: Request):
    product = next((p for p in products_db if p["id"] == new_order.product_id), None)

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND
        )
    if new_order.quantity <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Số lượng mua phải lớn hơn 0",
        )

    if new_order.quantity > product["stock"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sản phẩm không đủ số lượng trong kho",
        )

    product["stock"] -= new_order.quantity

    new_order = {
        "id": max([order["id"] for order in orders_db], default=0) + 1,
        "product_id": product["id"],
        "product_name": product["name"],
        "quantity": new_order.quantity,
        "unit_price": product["price"],
        "total_amount": new_order.quantity * product["price"],
    }

    orders_db.append(new_order)

    return api_response(
        status.HTTP_201_CREATED,
        "Tạo đơn hàng thành công",
        data=new_order,
        path=request.url.path,
    )
