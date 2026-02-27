from fastapi import APIRouter, HTTPException, status, Depends
from typing import List
from models import Customer
import db
import auth_utils

router = APIRouter(prefix="/api", dependencies=[Depends(auth_utils.get_current_user)])


@router.post("/customers", status_code=201)
def create_customer(customer: Customer):
    conn = db.get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO customers (name, email, phone, address, longitude, latitude) VALUES (?, ?, ?, ?, ?, ?)",
        (customer.name, customer.email, customer.phone, customer.address, customer.longitude, customer.latitude),
    )
    conn.commit()
    cid = cur.lastrowid
    cur.execute("SELECT * FROM customers WHERE id = ?", (cid,))
    row = cur.fetchone()
    conn.close()
    return dict(row)


@router.get("/customers", response_model=List[Customer])
def list_customers():
    conn = db.get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM customers")
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


@router.get("/customers/{customer_id}", response_model=Customer)
def get_customer(customer_id: int):
    conn = db.get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM customers WHERE id = ?", (customer_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    return dict(row)


@router.put("/customers/{customer_id}")
def update_customer(customer_id: int, customer: Customer):
    conn = db.get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM customers WHERE id = ?", (customer_id,))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    cur.execute(
        "UPDATE customers SET name = ?, email = ?, phone = ?, address = ?, longitude = ?, latitude = ? WHERE id = ?",
        (customer.name, customer.email, customer.phone, customer.address, customer.longitude, customer.latitude, customer_id),
    )
    conn.commit()
    cur.execute("SELECT * FROM customers WHERE id = ?", (customer_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row)


@router.delete("/customers/{customer_id}")
def delete_customer(customer_id: int):
    conn = db.get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM customers WHERE id = ?", (customer_id,))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    cur.execute("DELETE FROM customers WHERE id = ?", (customer_id,))
    conn.commit()
    conn.close()
    return {"deleted": True}
