from fastapi import APIRouter, HTTPException, status, Depends
from typing import List
from models import Order, OrderedItem, Payment
import db
import auth_utils

router = APIRouter(prefix="/api", dependencies=[Depends(auth_utils.get_current_user)])


# Orders CRUD
@router.post("/orders", status_code=201)
def create_order(order: Order, current_user: dict = Depends(auth_utils.get_current_user)):
    conn = db.get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO orders (customer_id, user_id, installments, down_payment, total, status, notes) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (order.customer_id, current_user["id"], order.installments, order.down_payment, order.total, order.status, order.notes),
    )
    conn.commit()
    oid = cur.lastrowid
    cur.execute("SELECT * FROM orders WHERE id = ?", (oid,))
    row = cur.fetchone()
    conn.close()
    return dict(row)


@router.get("/orders", response_model=List[Order])
def list_orders():
    conn = db.get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM orders")
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


@router.get("/orders/{order_id}", response_model=Order)
def get_order(order_id: int):
    conn = db.get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return dict(row)


@router.put("/orders/{order_id}")
def update_order(order_id: int, order: Order):
    conn = db.get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM orders WHERE id = ?", (order_id,))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    cur.execute(
        "UPDATE orders SET customer_id = ?, user_id = ?, installments = ?, down_payment = ?, total = ?, status = ?, notes = ? WHERE id = ?",
        (order.customer_id, order.user_id, order.installments, order.down_payment, order.total, order.status, order.notes, order_id),
    )
    conn.commit()
    cur.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row)


@router.delete("/orders/{order_id}")
def delete_order(order_id: int):
    conn = db.get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM orders WHERE id = ?", (order_id,))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    # delete related items and payments
    cur.execute("DELETE FROM ordered_items WHERE order_id = ?", (order_id,))
    cur.execute("DELETE FROM payments WHERE order_id = ?", (order_id,))
    cur.execute("DELETE FROM orders WHERE id = ?", (order_id,))
    conn.commit()
    conn.close()
    return {"deleted": True}


# Ordered items CRUD
@router.post("/orders/{order_id}/items", status_code=201)
def add_order_item(order_id: int, item: OrderedItem):
    conn = db.get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM orders WHERE id = ?", (order_id,))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    cur.execute(
        "INSERT INTO ordered_items (order_id, product_id, quantity, unit_price, total_price) VALUES (?, ?, ?, ?, ?)",
        (order_id, item.product_id, item.quantity, item.unit_price, item.total_price),
    )
    conn.commit()
    iid = cur.lastrowid
    cur.execute("SELECT * FROM ordered_items WHERE id = ?", (iid,))
    row = cur.fetchone()
    conn.close()
    return dict(row)


@router.get("/orders/{order_id}/items", response_model=List[OrderedItem])
def list_order_items(order_id: int):
    conn = db.get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM ordered_items WHERE order_id = ?", (order_id,))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


@router.put("/orders/{order_id}/items/{item_id}")
def update_order_item(order_id: int, item_id: int, item: OrderedItem):
    conn = db.get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM ordered_items WHERE id = ? AND order_id = ?", (item_id, order_id))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ordered item not found")
    cur.execute(
        "UPDATE ordered_items SET product_id = ?, quantity = ?, unit_price = ?, total_price = ? WHERE id = ?",
        (item.product_id, item.quantity, item.unit_price, item.total_price, item_id),
    )
    conn.commit()
    cur.execute("SELECT * FROM ordered_items WHERE id = ?", (item_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row)


@router.delete("/orders/{order_id}/items/{item_id}")
def delete_order_item(order_id: int, item_id: int):
    conn = db.get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM ordered_items WHERE id = ? AND order_id = ?", (item_id, order_id))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ordered item not found")
    cur.execute("DELETE FROM ordered_items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return {"deleted": True}


# Payments CRUD
@router.post("/orders/{order_id}/payments", status_code=201)
def add_payment(order_id: int, payment: Payment):
    conn = db.get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM orders WHERE id = ?", (order_id,))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    cur.execute(
        "INSERT INTO payments (order_id, amount, payment_date, payment_method, notes) VALUES (?, ?, ?, ?, ?)",
        (order_id, payment.amount, payment.payment_date, payment.payment_method, payment.notes),
    )
    conn.commit()
    pid = cur.lastrowid
    cur.execute("SELECT * FROM payments WHERE id = ?", (pid,))
    row = cur.fetchone()
    conn.close()
    return dict(row)


@router.get("/orders/{order_id}/payments", response_model=List[Payment])
def list_payments(order_id: int):
    conn = db.get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM payments WHERE order_id = ?", (order_id,))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


@router.delete("/orders/{order_id}/payments/{payment_id}")
def delete_payment(order_id: int, payment_id: int):
    conn = db.get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM payments WHERE id = ? AND order_id = ?", (payment_id, order_id))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found")
    cur.execute("DELETE FROM payments WHERE id = ?", (payment_id,))
    conn.commit()
    conn.close()
    return {"deleted": True}
