import uuid
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

app = FastAPI()

MENU_ITEMS = [
    {"id": "latte", "name": "Velvet Rosetta Latte", "category": "Drinks", "price": 170, "emoji": "☕"},
    {"id": "espresso", "name": "Double Shot Espresso", "category": "Drinks", "price": 130, "emoji": "🤎"},
    {"id": "cold_brew", "name": "Iced Hazelnut Cold Brew", "category": "Drinks", "price": 195, "emoji": "🧋"},
    {"id": "matcha", "name": "Ceremonial Iced Matcha", "category": "Drinks", "price": 220, "emoji": "🍵"},
    {"id": "hot_choc", "name": "Dark Belgian Hot Cocoa", "category": "Drinks", "price": 210, "emoji": "🍫"},
    {"id": "croissant", "name": "Almond Butter Croissant", "category": "Bakery", "price": 160, "emoji": "🥐"},
    {"id": "cinnamon_roll", "name": "Cardamom Cinnamon Roll", "category": "Bakery", "price": 175, "emoji": "🥯"},
    {"id": "banana_bread", "name": "Walnut Banana Loaf", "category": "Bakery", "price": 150, "emoji": "🍞"},
    {"id": "pancakes", "name": "Blueberry Ricotta Pancakes", "category": "Mains", "price": 270, "emoji": "🥞"},
    {"id": "sandwich", "name": "Chargrilled Paneer Focaccia", "category": "Mains", "price": 250, "emoji": "🥪"},
    {"id": "pasta", "name": "Truffle Mushroom Alfredo", "category": "Mains", "price": 330, "emoji": "🍝"},
    {"id": "avocado_toast", "name": "Sourdough Avocado Tartine", "category": "Mains", "price": 280, "emoji": "🥑"},
    {"id": "cheesecake", "name": "Lotus Biscoff Cheesecake", "category": "Dessert", "price": 230, "emoji": "🍰"},
    {"id": "tiramisu", "name": "Classic Espresso Tiramisu", "category": "Dessert", "price": 240, "emoji": "🍮"},
]

TABLES = [
    {"id": "T1", "name": "Window Table 1", "seats": 2, "zone": "window", "desc": "Sunlit street & olive-leaf view by the glass"},
    {"id": "T2", "name": "Corner Booth 2", "seats": 4, "zone": "booth", "desc": "Tucked-away warm wood booth for intimate chats"},
    {"id": "T3", "name": "Garden Patio 3", "seats": 4, "zone": "patio", "desc": "Breezy terrace surrounded by potted greenery"},
    {"id": "T4", "name": "Center Lounge 4", "seats": 6, "zone": "lounge", "desc": "Spacious central spot under warm pendant lamps"},
    {"id": "T5", "name": "Group Table 5", "seats": 8, "zone": "group", "desc": "Large social table built for big crew hangouts"},
]


class OrderItem(BaseModel):
    item_id: str
    quantity: int = Field(gt=0)


class BookingRequest(BaseModel):
    customer_name: str
    guests: int = Field(ge=1, le=8)
    time_slot: str
    table_id: str
    items: list[OrderItem] = []


@app.get("/api/cafe-data")
def get_cafe_data():
    return {"menu": MENU_ITEMS, "tables": TABLES}


@app.post("/api/book")
def create_booking(booking: BookingRequest):
    table = next((t for t in TABLES if t["id"] == booking.table_id), None)
    if not table:
        raise HTTPException(status_code=404, detail="Selected table not found.")
    if booking.guests > table["seats"]:
        raise HTTPException(
            status_code=400,
            detail=f"{table['name']} only seats {table['seats']} guests."
        )

    menu_lookup = {item["id"]: item for item in MENU_ITEMS}
    order_summary = []
    total_amount = 0

    for order in booking.items:
        menu_item = menu_lookup.get(order.item_id)
        if menu_item:
            subtotal = menu_item["price"] * order.quantity
            total_amount += subtotal
            order_summary.append({
                "name": menu_item["name"],
                "emoji": menu_item["emoji"],
                "quantity": order.quantity,
                "subtotal": subtotal
            })

    return {
        "booking_id": f"CF-{uuid.uuid4().hex[:6].upper()}",
        "customer_name": booking.customer_name,
        "guests": booking.guests,
        "time_slot": booking.time_slot,
        "table": table,
        "orders": order_summary,
        "total_amount": total_amount
    }

app.mount("/", StaticFiles(directory="public", html=True), name="public")