
# FestiveCart Mock Shopping Tools

# Mock order database
ORDERS = {
    "ORD1001": {
        "status": "Shipped",
        "product": "Samsung Galaxy M15",
        "expected_delivery": "10 December 2026"
    },
    "ORD1002": {
        "status": "Processing",
        "product": "Wireless Earbuds",
        "expected_delivery": "12 December 2026"
    },
    "ORD1003": {
        "status": "Delivered",
        "product": "Smart Watch",
        "expected_delivery": "5 December 2026"
    }
}


# Mock cart database
CARTS = {
    "CART001": {
        "original_price": 20000,
        "sale_price": 17000,
        "sale_active": True
    },
    "CART002": {
        "original_price": 15000,
        "sale_price": 15000,
        "sale_active": False
    }
}


# Mock coupon database
COUPONS = {
    "FESTIVE10": {
        "valid": True,
        "discount": 10,
        "message": "Coupon applied successfully."
    },
    "EXPIRED20": {
        "valid": False,
        "discount": 0,
        "message": "This coupon has expired."
    },
    "MIN5000": {
        "valid": False,
        "discount": 0,
        "message": "Minimum cart value of Rs. 5000 is required."
    }
}


def get_order_status(order_id):

    order = ORDERS.get(order_id)

    if not order:
        return {
            "success": False,
            "message": "Order not found. Please check your order ID."
        }

    return {
        "success": True,
        "order_id": order_id,
        **order
    }


def check_cart_price(cart_id):

    cart = CARTS.get(cart_id)

    if not cart:
        return {
            "success": False,
            "message": "Cart not found."
        }

    if cart["sale_active"]:
        return {
            "success": True,
            "message": "Festive sale price is applicable.",
            "original_price": cart["original_price"],
            "final_price": cart["sale_price"]
        }

    return {
        "success": True,
        "message": "No active sale discount on this cart.",
        "original_price": cart["original_price"],
        "final_price": cart["sale_price"]
    }


def check_coupon(coupon_code):

    coupon = COUPONS.get(coupon_code.upper())

    if not coupon:
        return {
            "success": False,
            "message": "Invalid coupon code."
        }

    return {
        "success": coupon["valid"],
        "coupon_code": coupon_code.upper(),
        "message": coupon["message"],
        "discount": coupon["discount"]
    }


# Test all mock tools
if __name__ == "__main__":

    print("\n===== ORDER STATUS TEST =====")
    print(get_order_status("ORD1001"))

    print("\n===== CART PRICE TEST =====")
    print(check_cart_price("CART001"))

    print("\n===== COUPON TEST =====")
    print(check_coupon("EXPIRED20"))
