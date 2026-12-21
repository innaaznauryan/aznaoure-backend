from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.models.cart import CartItem
from app.models.order import Order, OrderItem, OrderStatus
from app.models.product import Product
from app.schemas.order import OrderCreate


class OrderRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self, user_id: int, skip: int = 0, limit: int = 100) -> list[Order]:
        return (
            self.db.query(Order)
            .options(joinedload(Order.items))
            .filter(Order.user_id == user_id)
            .order_by(Order.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_id(self, order_id: int, user_id: int) -> Order | None:
        return (
            self.db.query(Order)
            .options(joinedload(Order.items))
            .filter(Order.id == order_id, Order.user_id == user_id)
            .first()
        )

    def get_by_id_admin(self, order_id: int) -> Order | None:
        return (
            self.db.query(Order)
            .options(joinedload(Order.items))
            .filter(Order.id == order_id)
            .first()
        )

    def create(self, user_id: int, order_data: OrderCreate) -> Order:
        requested_quantities: dict[str, int] = {}
        for item in order_data.items:
            requested_quantities[item.product_id] = (
                requested_quantities.get(item.product_id, 0) + item.quantity
            )

        try:
            products = (
                self.db.query(Product)
                .filter(Product.id.in_(requested_quantities))
                .order_by(Product.id)
                .with_for_update()
                .all()
            )
            products_by_id = {product.id: product for product in products}

            for product_id, quantity in requested_quantities.items():
                product = products_by_id.get(product_id)
                if product is None:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Product '{product_id}' not found",
                    )
                if quantity > product.available:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail=f"Insufficient stock for product '{product_id}'",
                    )

            for product_id, quantity in requested_quantities.items():
                products_by_id[product_id].available -= quantity

            subtotal = sum(
                item.unit_price * item.quantity for item in order_data.items
            )
            total_amount = subtotal + order_data.shipping_cost

            order = Order(
                user_id=user_id,
                email=order_data.email,
                phone=order_data.phone,
                first_name=order_data.first_name,
                last_name=order_data.last_name,
                address=order_data.address,
                city=order_data.city,
                zip_code=order_data.zip_code,
                country=order_data.country,
                subtotal=subtotal,
                shipping_cost=order_data.shipping_cost,
                total_amount=total_amount,
                status=OrderStatus.confirmed,
                items=[
                    OrderItem(
                        product_id=item.product_id,
                        product_name=products_by_id[item.product_id].name["en"],
                        quantity=item.quantity,
                        unit_price=item.unit_price,
                    )
                    for item in order_data.items
                ],
            )

            self.db.add(order)
            self.db.query(CartItem).filter(CartItem.user_id == user_id).delete(
                synchronize_session=False
            )
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        self.db.refresh(order)
        return self.get_by_id(order.id, user_id)

    def update_status(self, order: Order, status: OrderStatus) -> Order:
        order.status = status
        self.db.commit()
        self.db.refresh(order)
        return order
