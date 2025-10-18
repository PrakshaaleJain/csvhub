from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.responses import JSONResponse
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import IntegrityError
import csv
from io import StringIO

app = FastAPI(title="Product Upload API")

# --- Database setup ---
DATABASE_URL = "sqlite:///./products.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class Product(Base):
    __tablename__ = "products"  
    sku = Column(String, primary_key=True, unique=True, nullable=False)
    name = Column(String, nullable=False)
    brand = Column(String, nullable=False)
    color = Column(String)
    size = Column(String)
    mrp = Column(Integer, nullable=False)
    price = Column(Integer, nullable=False)
    quantity = Column(Integer, nullable=False)

Base.metadata.create_all(bind=engine)


# --- Helper: validate a single CSV row using Product model ---
def validate_row(row):
    required_fields = ["sku", "name", "brand", "mrp", "price"]
    
    for field in required_fields:
        if not row.get(field) or str(row.get(field)).strip() == "":
            return False, f"Missing required field: {field}"

    try:
        validated_data = {
            "sku": str(row["sku"]).strip(),
            "name": str(row["name"]).strip(),
            "brand": str(row["brand"]).strip(),
            "color": str(row.get("color", "")).strip(),
            "size": str(row.get("size", "")).strip(),
            "mrp": int(row["mrp"]),
            "price": int(row["price"]),
            "quantity": int(row.get("quantity", 0)),
        }
    except (ValueError, TypeError):
        return False, "mrp/price/quantity must be integers"

    # rule validations
    if validated_data["price"] > validated_data["mrp"]:
        return False, "Price cannot be greater than MRP"
    if validated_data["quantity"] < 0:
        return False, "Quantity cannot be negative"

    return True, validated_data


@app.post("/upload")
async def upload_csv(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files allowed")

    content = (await file.read()).decode("utf-8")
    reader = csv.DictReader(StringIO(content))
    db = SessionLocal()
    stored = 0
    failed = []

    for i, row in enumerate(reader, start=2):  # since i=1 is header
        ok, data = validate_row(row)
        if not ok:
            failed.append({"row": i, "reason": data})
            continue

        try:
            product = Product(**data)
            db.add(product)
            db.commit()
            stored += 1
        except IntegrityError as e:
            db.rollback()
            failed.append({"row": i, "reason": "Duplicate SKU or constraint violation"})
        except Exception as e:
            db.rollback()
            failed.append({"row": i, "reason": str(e)})

    db.close()
    return {"stored": stored, "failed": failed}


@app.get("/products")
def list_products(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
):
    db = SessionLocal()
    offset = (page - 1) * limit
    products = db.query(Product).offset(offset).limit(limit).all()
    db.close()
    
    result = [
        {
            "sku": p.sku,
            "name": p.name,
            "brand": p.brand,
            "color": p.color,
            "size": p.size,
            "mrp": p.mrp,
            "price": p.price,
            "quantity": p.quantity,
        }
        for p in products
    ]
    
    return JSONResponse(content=result)


@app.get("/products/search")
def search_products(
    brand: str | None = None,
    color: str | None = None,
    max_price: int | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
):
    db = SessionLocal()
    query = db.query(Product)

    if brand:
        query = query.filter(Product.brand == brand)
    if color:
        query = query.filter(Product.color == color)
    if max_price is not None:
        query = query.filter(Product.price <= max_price)

    offset = (page - 1) * limit
    results = query.offset(offset).limit(limit).all()
    db.close()
    return [
        {
            "sku": p.sku,
            "name": p.name,
            "brand": p.brand,
            "color": p.color,
            "size": p.size,
            "mrp": p.mrp,
            "price": p.price,
            "quantity": p.quantity,
        }
        for p in results
    ]
