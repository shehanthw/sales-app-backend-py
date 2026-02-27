from fastapi import APIRouter, HTTPException, status, Depends
from typing import List
from models import Product
import db
import auth_utils

router = APIRouter(prefix="/api", dependencies=[Depends(auth_utils.get_current_user)])


@router.post("/products", status_code=201)
def create_product(product: Product):
    conn = db.get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO products (name, description, buying_price, selling_price, weight, quantity) VALUES (?, ?, ?, ?, ?, ?)",
        (product.name, product.description, product.buying_price, product.selling_price, product.weight, product.quantity),
    )
    conn.commit()
    pid = cur.lastrowid
    cur.execute("SELECT * FROM products WHERE id = ?", (pid,))
    row = cur.fetchone()
    conn.close()
    return dict(row)


@router.get("/products", response_model=List[Product])
def list_products():
    conn = db.get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM products")
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


@router.get("/products/{product_id}", response_model=Product)
def get_product(product_id: int):
    conn = db.get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM products WHERE id = ?", (product_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return dict(row)


@router.put("/products/{product_id}")
def update_product(product_id: int, product: Product):
    conn = db.get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM products WHERE id = ?", (product_id,))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    cur.execute(
        "UPDATE products SET name = ?, description = ?, buying_price = ?, selling_price = ?, weight = ?, quantity = ? WHERE id = ?",
        (product.name, product.description, product.buying_price, product.selling_price, product.weight, product.quantity, product_id),
    )
    conn.commit()
    cur.execute("SELECT * FROM products WHERE id = ?", (product_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row)


@router.delete("/products/{product_id}")
def delete_product(product_id: int):
    conn = db.get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM products WHERE id = ?", (product_id,))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    cur.execute("DELETE FROM products WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()
    return {"deleted": True}
