from typing import List, Optional
from fastapi import FastAPI, Request, Query, HTTPException
from pydantic import BaseModel
import os

my_app = FastAPI(title="Cafe Management System API", version="1.0.0")

MENU_FILE = "menu.txt"
ORDER_FILE = "orders.txt"
NAME_OF_LOG_FILE = "cafe_log.txt"


def write_to_log_book(endpoint_name: str, data_we_got: dict, name_of_user: str, age_of_user: str):
    note_to_write = f"{endpoint_name} | {data_we_got} | User: {name_of_user} (Age: {age_of_user})\n"
    with open(NAME_OF_LOG_FILE, "a", encoding="utf-8") as my_file:
        my_file.write(note_to_write)



class MenuItemIn(BaseModel):
    name: str
    price: float


class MenuItemOut(BaseModel):
    id: int
    name: str
    price: float


class OrderIn(BaseModel):
    customer: str
    item_id: int
    qty: int


class OrderOut(BaseModel):
    order_id: int
    customer: str
    item_id: int
    qty: int



def _ensure_files_exist():
    for fn in (MENU_FILE, ORDER_FILE, NAME_OF_LOG_FILE):
        if not os.path.exists(fn):
            open(fn, "a", encoding="utf-8").close()


def _read_menu_file() -> List[MenuItemOut]:
    items: List[MenuItemOut] = []
    try:
        with open(MENU_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split(",")
                if len(parts) < 3:
                    continue
                try:
                    _id = int(parts[0])
                    _name = parts[1]
                    _price = float(parts[2])
                except ValueError:
                    continue
                items.append(MenuItemOut(id=_id, name=_name, price=_price))
    except FileNotFoundError:
        pass
    return items


def _write_menu_file(items: List[MenuItemOut]):
    with open(MENU_FILE, "w", encoding="utf-8") as f:
        for it in items:
            f.write(f"{it.id},{it.name},{it.price}\n")


def _read_order_file() -> List[OrderOut]:
    orders: List[OrderOut] = []
    try:
        with open(ORDER_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split(",")
                if len(parts) < 4:
                    continue
                try:
                    oid = int(parts[0])
                    customer = parts[1]
                    item_id = int(parts[2])
                    qty = int(parts[3])
                except ValueError:
                    continue
                orders.append(OrderOut(order_id=oid, customer=customer, item_id=item_id, qty=qty))
    except FileNotFoundError:
        pass
    return orders


def _write_order_file(orders: List[OrderOut]):
    with open(ORDER_FILE, "w", encoding="utf-8") as f:
        for o in orders:
            f.write(f"{o.order_id},{o.customer},{o.item_id},{o.qty}\n")


_ensure_files_exist()



@my_app.get("/menu", response_model=List[MenuItemOut])
def get_menu(request: Request,
             max_price: Optional[float] = Query(None, description="Optional maximum price filter"),
             name_contains: Optional[str] = Query(None, description="Optional name substring filter")):
   

    user_name = request.headers.get("NameOfuser", "Unknown")
    user_age = request.headers.get("AgeOfUser", "Unknown")
    filters = {"max_price": max_price, "name_contains": name_contains}
    write_to_log_book("/menu", filters, user_name, user_age)

    items = _read_menu_file()
    results = []
    for it in items:
        if max_price is not None and it.price > max_price:
            continue
        if name_contains is not None and name_contains.lower() not in it.name.lower():
            continue
        results.append(it)
    return results


@my_app.post("/menu/add")
def add_menu_item(item: MenuItemIn, request: Request):
    user_name = request.headers.get("NameOfuser", "Unknown")
    user_age = request.headers.get("AgeOfUser", "Unknown")
    # normalize incoming model to dict (pydantic v2/v1)
    try:
        item_data = item.model_dump()
    except AttributeError:
        item_data = item.dict()
    write_to_log_book("/menu/add", item_data, user_name, user_age)

    items = _read_menu_file()
    new_id = max([i.id for i in items]) + 1 if items else 1
    new_item = MenuItemOut(id=new_id, name=item.name, price=item.price)
    items.append(new_item)
    _write_menu_file(items)
    return {"status": "success", "message": "Menu item added", "id": new_id, "item": new_item}


@my_app.put("/menu/{item_id}")
def update_menu(item_id: int, item: MenuItemIn, request: Request):
    user_name = request.headers.get("NameOfuser", "Unknown")
    user_age = request.headers.get("AgeOfUser", "Unknown")
    try:
        item_data = item.model_dump()
    except AttributeError:
        item_data = item.dict()
    write_to_log_book(f"/menu/{item_id}", item_data, user_name, user_age)

    items = _read_menu_file()
    updated = False
    for i, it in enumerate(items):
        if it.id == item_id:
            items[i] = MenuItemOut(id=item_id, name=item.name, price=item.price)
            updated = True
            break
    if not updated:
        raise HTTPException(status_code=404, detail=f"Menu item with id {item_id} not found")
    _write_menu_file(items)
    return {"status": "success", "updated": True, "item": {"id": item_id, "name": item.name, "price": item.price}}


@my_app.delete("/menu/{item_id}")
def delete_menu(item_id: int, request: Request):
    user_name = request.headers.get("NameOfuser", "Unknown")
    user_age = request.headers.get("AgeOfUser", "Unknown")
    write_to_log_book(f"/menu/{item_id}", {"action": "delete"}, user_name, user_age)

    items = _read_menu_file()
    new_items = [it for it in items if it.id != item_id]
    deleted = len(new_items) != len(items)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Menu item with id {item_id} not found")
    _write_menu_file(new_items)
    return {"status": "success", "deleted": True}



@my_app.get("/orders", response_model=List[OrderOut])
def get_orders(request: Request,
               customer: Optional[str] = Query(None, description="Filter by customer name")):
    user_name = request.headers.get("NameOfuser", "Unknown")
    user_age = request.headers.get("AgeOfUser", "Unknown")
    filters = {"customer": customer}
    write_to_log_book("/orders", filters, user_name, user_age)

    orders = _read_order_file()
    if customer:
        orders = [o for o in orders if customer.lower() in o.customer.lower()]
    return orders


@my_app.post("/orders/add")
def add_order(order: OrderIn, request: Request):
    user_name = request.headers.get("NameOfuser", "Unknown")
    user_age = request.headers.get("AgeOfUser", "Unknown")
    try:
        order_data = order.model_dump()
    except AttributeError:
        order_data = order.dict()
    write_to_log_book("/orders/add", order_data, user_name, user_age)

    # basic validation: check item exists
    menu_items = _read_menu_file()
    if not any(mi.id == order.item_id for mi in menu_items):
        raise HTTPException(status_code=400, detail=f"Item ID {order.item_id} not found in menu")

    orders = _read_order_file()
    new_id = max([o.order_id for o in orders]) + 1 if orders else 1001
    new_order = OrderOut(order_id=new_id, customer=order.customer, item_id=order.item_id, qty=order.qty)
    orders.append(new_order)
    _write_order_file(orders)
    return {"status": "success", "message": "Order created", "order_id": new_id, "order": new_order}


@my_app.put("/orders/{order_id}")
def update_order(order_id: int, order: OrderIn, request: Request):
    user_name = request.headers.get("NameOfuser", "Unknown")
    user_age = request.headers.get("AgeOfUser", "Unknown")
    try:
        order_data = order.model_dump()
    except AttributeError:
        order_data = order.dict()
    write_to_log_book(f"/orders/{order_id}", order_data, user_name, user_age)

    orders = _read_order_file()
    updated = False
    for i, o in enumerate(orders):
        if o.order_id == order_id:
            menu_items = _read_menu_file()
            if not any(mi.id == order.item_id for mi in menu_items):
                raise HTTPException(status_code=400, detail=f"Item ID {order.item_id} not found in menu")
            orders[i] = OrderOut(order_id=order_id, customer=order.customer, item_id=order.item_id, qty=order.qty)
            updated = True
            break
    if not updated:
        raise HTTPException(status_code=404, detail=f"Order with id {order_id} not found")
    _write_order_file(orders)
    return {"status": "success", "updated": True, "order": {"order_id": order_id, **(order.dict() if hasattr(order, 'dict') else order.model_dump())}}


@my_app.delete("/orders/{order_id}")
def delete_order(order_id: int, request: Request):
    user_name = request.headers.get("NameOfuser", "Unknown")
    user_age = request.headers.get("AgeOfUser", "Unknown")
    write_to_log_book(f"/orders/{order_id}", {"action": "delete"}, user_name, user_age)

    orders = _read_order_file()
    new_orders = [o for o in orders if o.order_id != order_id]
    deleted = len(new_orders) != len(orders)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Order with id {order_id} not found")
    _write_order_file(new_orders)
    return {"status": "success", "deleted": True}
