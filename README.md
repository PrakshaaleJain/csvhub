# CSV Hub - Product Management API

A FastAPI-based REST API for uploading, storing, and managing product data from CSV files with validation and search capabilities.

## Features

- **CSV Upload**: Parse and validate CSV files with product data
- **Data Validation**: Comprehensive validation rules for product fields
- **Database Storage**: SQLite database for persistent storage
- **Product Listing**: Paginated product listing with search filters
- **Search API**: Advanced search by brand, color, price range

## Tech Stack

- **Backend**: FastAPI (Python)
- **Database**: SQLite with SQLAlchemy ORM
- **Validation**: Custom validation using SQLAlchemy models
- **Server**: Uvicorn ASGI server

## Setup Instructions

### Prerequisites

- Python 3.8+
- pip (Python package manager)

### Installation

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd csvhub
```

2. **Install dependencies**
```bash
pip install fastapi uvicorn sqlalchemy python-multipart
```

3. **Start the server**
```bash
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

4. **Verify installation**
```bash
curl http://localhost:8000/docs
```
The API documentation will be available at: http://localhost:8000/docs

## Database Schema

### Product Model
```sql
CREATE TABLE products (
    sku VARCHAR PRIMARY KEY,
    name VARCHAR NOT NULL,
    brand VARCHAR NOT NULL,
    color VARCHAR,
    size VARCHAR,
    mrp INTEGER NOT NULL,
    price INTEGER NOT NULL,
    quantity INTEGER NOT NULL
);
```

## API Documentation

### 1. Upload CSV File

**Endpoint**: `POST /upload`

**Description**: Upload and process a CSV file containing product data

**Request**:
```bash
curl -X POST -F "file=@products.csv" http://localhost:8000/upload
```

**CSV Format**:
```csv
sku,name,brand,color,size,mrp,price,quantity
TSHIRT-RED-001,Classic Cotton T-Shirt,StreamThreads,Red,M,799,499,20
JEANS-BLU-032,Slim Fit Jeans,DenimWorks,Blue,32,1999,1599,15
```

**Validation Rules**:
- Required fields: `sku`, `name`, `brand`, `mrp`, `price`
- `price` must be ≤ `mrp`
- `quantity` must be ≥ 0
- `mrp`, `price`, `quantity` must be integers

**Response**:
```json
{
  "stored": 20,
  "failed": []
}
```

**Error Response** (with validation failures):
```json
{
  "stored": 18,
  "failed": [
    {
      "row": 5,
      "reason": "Price cannot be greater than MRP"
    },
    {
      "row": 12,
      "reason": "Missing required field: sku"
    }
  ]
}
```

### 2. List Products

**Endpoint**: `GET /products`

**Description**: Retrieve all products with pagination support

**Parameters**:
- `page` (optional): Page number (default: 1)
- `limit` (optional): Items per page (default: 20, max: 100)

**Request**:
```bash
curl "http://localhost:8000/products?page=1&limit=10"
```

**Response**:
```json
[
  {
    "sku": "TSHIRT-RED-001",
    "name": "Classic Cotton T-Shirt",
    "brand": "StreamThreads",
    "color": "Red",
    "size": "M",
    "mrp": 799,
    "price": 499,
    "quantity": 20
  },
  {
    "sku": "JEANS-BLU-032",
    "name": "Slim Fit Jeans",
    "brand": "DenimWorks",
    "color": "Blue",
    "size": "32",
    "mrp": 1999,
    "price": 1599,
    "quantity": 15
  }
]
```

### 3. Search Products

**Endpoint**: `GET /products/search`

**Description**: Search products with multiple filter criteria

**Parameters**:
- `brand` (optional): Filter by brand name
- `color` (optional): Filter by color
- `min_price` (optional): Minimum price filter
- `max_price` (optional): Maximum price filter
- `page` (optional): Page number (default: 1)
- `limit` (optional): Items per page (default: 20, max: 100)

**Sample Requests**:

**Search by brand**:
```bash
curl "http://localhost:8000/products/search?brand=StreamThreads"
```

**Search by color**:
```bash
curl "http://localhost:8000/products/search?color=Red"
```

**Search by price range**:
```bash
curl "http://localhost:8000/products/search?min_price=500&max_price=1000"
```

**Combined search with pagination**:
```bash
curl "http://localhost:8000/products/search?brand=StreamThreads&min_price=400&max_price=800&page=1&limit=5"
```

**Response**: Same format as `/products` endpoint

## Testing

### Sample Data

A sample CSV file (`products.csv`) is included with 20 product records for testing.

### Test Commands

1. **Upload sample data**:
```bash
curl -X POST -F "file=@products.csv" http://localhost:8000/upload
```

2. **List all products**:
```bash
curl http://localhost:8000/products
```

3. **Search by brand**:
```bash
curl "http://localhost:8000/products/search?brand=StreamThreads"
```

4. **Pretty-print JSON** (requires jq):
```bash
curl http://localhost:8000/products | jq
```

### Interactive API Documentation

FastAPI provides automatic interactive API documentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Error Handling

The API handles various error scenarios:

- **400 Bad Request**: Invalid file format or missing required fields
- **422 Unprocessable Entity**: Validation errors
- **500 Internal Server Error**: Database or server errors

## File Structure

```
csvhub/
├── main.py              # Main FastAPI application
├── products.csv         # Sample test data
├── products.db          # SQLite database (created automatically)
└── README.md           # This documentation
```

## Development

### Code Structure

- **Database Models**: SQLAlchemy models in `main.py`
- **Validation**: Custom validation logic using Product model constraints
- **API Routes**: FastAPI endpoints with proper error handling
- **Database**: SQLite with session management

### Key Functions

- `validate_row()`: Validates individual CSV rows against business rules
- `upload_csv()`: Handles file upload and bulk data processing
- `list_products()`: Paginated product listing
- `search_products()`: Advanced product search with filters

## License

This project is created as an assignment deliverable.

---

**Note**: This API is designed for demonstration purposes. For production use, consider adding authentication, rate limiting, and more robust error handling.
