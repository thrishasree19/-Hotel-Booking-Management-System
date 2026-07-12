import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .db import (
    hotels_collection,
    rooms_collection,
    customers_collection,
    bookings_collection,
    payments_collection,
)

# Helper function to serialize Mongo documents
def serialize_doc(doc):
    if doc is None:
        return None
    doc = dict(doc)
    if "_id" in doc:
        doc["_id"] = str(doc["_id"])
    return doc

def serialize_list(cursor):
    return [serialize_doc(doc) for doc in cursor]


# =====================================================================
# MODULE 1: Hotel Management
# =====================================================================

@csrf_exempt
@require_http_methods(["POST"])
def add_hotel(request):
    try:
        data = json.loads(request.body)
        
        # Validation
        required_fields = ["hotel_id", "hotel_name", "location", "city", "rating", "contact", "email"]
        for field in required_fields:
            if field not in data:
                return JsonResponse({"error": f"Missing field: {field}"}, status=400)
                
        # Check if already exists
        if hotels_collection.find_one({"hotel_id": int(data["hotel_id"])}):
            return JsonResponse({"error": f"Hotel with ID {data['hotel_id']} already exists"}, status=400)
            
        hotel = {
            "hotel_id": int(data["hotel_id"]),
            "hotel_name": str(data["hotel_name"]),
            "location": str(data["location"]),
            "city": str(data["city"]),
            "rating": float(data["rating"]),
            "contact": str(data["contact"]),
            "email": str(data["email"])
        }
        
        hotels_collection.insert_one(hotel)
        return JsonResponse({"message": "Hotel added successfully", "hotel": serialize_doc(hotel)}, status=201)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@require_http_methods(["GET"])
def view_all_hotels(request):
    try:
        hotels = serialize_list(hotels_collection.find())
        return JsonResponse(hotels, safe=False, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
@require_http_methods(["PUT"])
def update_hotel(request, hotel_id):
    try:
        data = json.loads(request.body)
        hotel = hotels_collection.find_one({"hotel_id": int(hotel_id)})
        if not hotel:
            return JsonResponse({"error": "Hotel not found"}, status=404)
            
        update_fields = {}
        for field in ["hotel_name", "location", "city", "rating", "contact", "email"]:
            if field in data:
                if field == "rating":
                    update_fields[field] = float(data[field])
                else:
                    update_fields[field] = str(data[field])
                    
        if not update_fields:
            return JsonResponse({"message": "No changes made"}, status=200)
            
        hotels_collection.update_one({"hotel_id": int(hotel_id)}, {"$set": update_fields})
        updated_hotel = hotels_collection.find_one({"hotel_id": int(hotel_id)})
        return JsonResponse({"message": "Hotel updated successfully", "hotel": serialize_doc(updated_hotel)}, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
@require_http_methods(["DELETE"])
def delete_hotel(request, hotel_id):
    try:
        result = hotels_collection.delete_one({"hotel_id": int(hotel_id)})
        if result.deleted_count == 0:
            return JsonResponse({"error": "Hotel not found"}, status=404)
        return JsonResponse({"message": "Hotel deleted successfully"}, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


# =====================================================================
# MODULE 2: Room Management
# =====================================================================

@csrf_exempt
@require_http_methods(["POST"])
def add_room(request):
    try:
        data = json.loads(request.body)
        required_fields = ["room_id", "hotel_name", "room_number", "room_type", "price", "capacity", "status"]
        for field in required_fields:
            if field not in data:
                return JsonResponse({"error": f"Missing field: {field}"}, status=400)
                
        if rooms_collection.find_one({"room_id": int(data["room_id"])}):
            return JsonResponse({"error": f"Room with ID {data['room_id']} already exists"}, status=400)
            
        room = {
            "room_id": int(data["room_id"]),
            "hotel_name": str(data["hotel_name"]),
            "room_number": int(data["room_number"]),
            "room_type": str(data["room_type"]),
            "price": float(data["price"]),
            "capacity": int(data["capacity"]),
            "status": str(data["status"])  # "Available" or "Booked"
        }
        
        rooms_collection.insert_one(room)
        return JsonResponse({"message": "Room added successfully", "room": serialize_doc(room)}, status=201)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@require_http_methods(["GET"])
def view_all_rooms(request):
    try:
        rooms = serialize_list(rooms_collection.find())
        return JsonResponse(rooms, safe=False, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
@require_http_methods(["PUT"])
def update_room(request, room_id):
    try:
        data = json.loads(request.body)
        room = rooms_collection.find_one({"room_id": int(room_id)})
        if not room:
            return JsonResponse({"error": "Room not found"}, status=404)
            
        update_fields = {}
        for field in ["hotel_name", "room_number", "room_type", "price", "capacity", "status"]:
            if field in data:
                if field in ["room_number", "capacity"]:
                    update_fields[field] = int(data[field])
                elif field == "price":
                    update_fields[field] = float(data[field])
                else:
                    update_fields[field] = str(data[field])
                    
        if not update_fields:
            return JsonResponse({"message": "No changes made"}, status=200)
            
        rooms_collection.update_one({"room_id": int(room_id)}, {"$set": update_fields})
        updated_room = rooms_collection.find_one({"room_id": int(room_id)})
        return JsonResponse({"message": "Room updated successfully", "room": serialize_doc(updated_room)}, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
@require_http_methods(["DELETE"])
def delete_room(request, room_id):
    try:
        result = rooms_collection.delete_one({"room_id": int(room_id)})
        if result.deleted_count == 0:
            return JsonResponse({"error": "Room not found"}, status=404)
        return JsonResponse({"message": "Room deleted successfully"}, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


# =====================================================================
# MODULE 3: Customer Management
# =====================================================================

@csrf_exempt
@require_http_methods(["POST"])
def add_customer(request):
    try:
        data = json.loads(request.body)
        required_fields = ["customer_id", "full_name", "email", "phone", "city", "address"]
        for field in required_fields:
            if field not in data:
                return JsonResponse({"error": f"Missing field: {field}"}, status=400)
                
        if customers_collection.find_one({"customer_id": int(data["customer_id"])}):
            return JsonResponse({"error": f"Customer with ID {data['customer_id']} already exists"}, status=400)
            
        customer = {
            "customer_id": int(data["customer_id"]),
            "full_name": str(data["full_name"]),
            "email": str(data["email"]),
            "phone": str(data["phone"]),
            "city": str(data["city"]),
            "address": str(data["address"])
        }
        
        customers_collection.insert_one(customer)
        return JsonResponse({"message": "Customer registered successfully", "customer": serialize_doc(customer)}, status=201)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@require_http_methods(["GET"])
def view_all_customers(request):
    try:
        customers = serialize_list(customers_collection.find())
        return JsonResponse(customers, safe=False, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
@require_http_methods(["PUT"])
def update_customer(request, customer_id):
    try:
        data = json.loads(request.body)
        customer = customers_collection.find_one({"customer_id": int(customer_id)})
        if not customer:
            return JsonResponse({"error": "Customer not found"}, status=404)
            
        update_fields = {}
        for field in ["full_name", "email", "phone", "city", "address"]:
            if field in data:
                update_fields[field] = str(data[field])
                
        if not update_fields:
            return JsonResponse({"message": "No changes made"}, status=200)
            
        customers_collection.update_one({"customer_id": int(customer_id)}, {"$set": update_fields})
        updated_customer = customers_collection.find_one({"customer_id": int(customer_id)})
        return JsonResponse({"message": "Customer updated successfully", "customer": serialize_doc(updated_customer)}, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
@require_http_methods(["DELETE"])
def delete_customer(request, customer_id):
    try:
        result = customers_collection.delete_one({"customer_id": int(customer_id)})
        if result.deleted_count == 0:
            return JsonResponse({"error": "Customer not found"}, status=404)
        return JsonResponse({"message": "Customer deleted successfully"}, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


# =====================================================================
# MODULE 4: Booking Management
# =====================================================================

@csrf_exempt
@require_http_methods(["POST"])
def add_booking(request):
    try:
        data = json.loads(request.body)
        required_fields = ["booking_id", "customer_name", "hotel_name", "room_number", "check_in", "check_out", "total_amount", "booking_status"]
        for field in required_fields:
            if field not in data:
                return JsonResponse({"error": f"Missing field: {field}"}, status=400)
                
        if bookings_collection.find_one({"booking_id": int(data["booking_id"])}):
            return JsonResponse({"error": f"Booking with ID {data['booking_id']} already exists"}, status=400)
            
        # Update room status to Booked if booking is Confirmed or Pending
        if str(data["booking_status"]) in ["Confirmed", "Pending"]:
            rooms_collection.update_one(
                {"hotel_name": str(data["hotel_name"]), "room_number": int(data["room_number"])},
                {"$set": {"status": "Booked"}}
            )
            
        booking = {
            "booking_id": int(data["booking_id"]),
            "customer_name": str(data["customer_name"]),
            "hotel_name": str(data["hotel_name"]),
            "room_number": int(data["room_number"]),
            "check_in": str(data["check_in"]),
            "check_out": str(data["check_out"]),
            "total_amount": float(data["total_amount"]),
            "booking_status": str(data["booking_status"])  # "Confirmed", "Pending", "Cancelled"
        }
        
        bookings_collection.insert_one(booking)
        return JsonResponse({"message": "Booking made successfully", "booking": serialize_doc(booking)}, status=201)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@require_http_methods(["GET"])
def view_all_bookings(request):
    try:
        bookings = serialize_list(bookings_collection.find())
        return JsonResponse(bookings, safe=False, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
@require_http_methods(["PUT"])
def update_booking(request, booking_id):
    try:
        data = json.loads(request.body)
        booking = bookings_collection.find_one({"booking_id": int(booking_id)})
        if not booking:
            return JsonResponse({"error": "Booking not found"}, status=404)
            
        # Keep track of old hotel/room/status to update room collection if needed
        old_hotel = booking.get("hotel_name")
        old_room = booking.get("room_number")
        old_status = booking.get("booking_status")
        
        update_fields = {}
        for field in ["customer_name", "hotel_name", "room_number", "check_in", "check_out", "total_amount", "booking_status"]:
            if field in data:
                if field == "room_number":
                    update_fields[field] = int(data[field])
                elif field == "total_amount":
                    update_fields[field] = float(data[field])
                else:
                    update_fields[field] = str(data[field])
                    
        if not update_fields:
            return JsonResponse({"message": "No changes made"}, status=200)
            
        bookings_collection.update_one({"booking_id": int(booking_id)}, {"$set": update_fields})
        updated_booking = bookings_collection.find_one({"booking_id": int(booking_id)})
        
        # If booking status changed to Cancelled, release the room
        new_status = updated_booking.get("booking_status")
        new_hotel = updated_booking.get("hotel_name")
        new_room = updated_booking.get("room_number")
        
        # Release the old room if the room changed or if status changed to Cancelled
        if (old_status in ["Confirmed", "Pending"]) and (new_status == "Cancelled" or old_hotel != new_hotel or old_room != new_room):
            rooms_collection.update_one(
                {"hotel_name": old_hotel, "room_number": old_room},
                {"$set": {"status": "Available"}}
            )
            
        # Reserve new room if needed
        if (new_status in ["Confirmed", "Pending"]) and (old_status == "Cancelled" or old_hotel != new_hotel or old_room != new_room):
            rooms_collection.update_one(
                {"hotel_name": new_hotel, "room_number": new_room},
                {"$set": {"status": "Booked"}}
            )
            
        return JsonResponse({"message": "Booking updated successfully", "booking": serialize_doc(updated_booking)}, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
@require_http_methods(["DELETE"])
def delete_booking(request, booking_id):
    try:
        booking = bookings_collection.find_one({"booking_id": int(booking_id)})
        if not booking:
            return JsonResponse({"error": "Booking not found"}, status=404)
            
        # Release the room when deleting booking
        rooms_collection.update_one(
            {"hotel_name": booking.get("hotel_name"), "room_number": booking.get("room_number")},
            {"$set": {"status": "Available"}}
        )
        
        bookings_collection.delete_one({"booking_id": int(booking_id)})
        return JsonResponse({"message": "Booking deleted successfully"}, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


# =====================================================================
# MODULE 5: Payment Management
# =====================================================================

@csrf_exempt
@require_http_methods(["POST"])
def add_payment(request):
    try:
        data = json.loads(request.body)
        required_fields = ["payment_id", "booking_id", "customer_name", "amount", "payment_method", "payment_status"]
        for field in required_fields:
            if field not in data:
                return JsonResponse({"error": f"Missing field: {field}"}, status=400)
                
        if payments_collection.find_one({"payment_id": int(data["payment_id"])}):
            return JsonResponse({"error": f"Payment with ID {data['payment_id']} already exists"}, status=400)
            
        payment = {
            "payment_id": int(data["payment_id"]),
            "booking_id": int(data["booking_id"]),
            "customer_name": str(data["customer_name"]),
            "amount": float(data["amount"]),
            "payment_method": str(data["payment_method"]),  # "UPI", "Credit Card", "Debit Card", "Net Banking", "Cash"
            "payment_status": str(data["payment_status"])  # "Success", "Pending", "Failed"
        }
        
        payments_collection.insert_one(payment)
        return JsonResponse({"message": "Payment recorded successfully", "payment": serialize_doc(payment)}, status=201)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@require_http_methods(["GET"])
def view_all_payments(request):
    try:
        payments = serialize_list(payments_collection.find())
        return JsonResponse(payments, safe=False, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
@require_http_methods(["PUT"])
def update_payment(request, payment_id):
    try:
        data = json.loads(request.body)
        payment = payments_collection.find_one({"payment_id": int(payment_id)})
        if not payment:
            return JsonResponse({"error": "Payment not found"}, status=404)
            
        update_fields = {}
        for field in ["booking_id", "customer_name", "amount", "payment_method", "payment_status"]:
            if field in data:
                if field == "booking_id":
                    update_fields[field] = int(data[field])
                elif field == "amount":
                    update_fields[field] = float(data[field])
                else:
                    update_fields[field] = str(data[field])
                    
        if not update_fields:
            return JsonResponse({"message": "No changes made"}, status=200)
            
        payments_collection.update_one({"payment_id": int(payment_id)}, {"$set": update_fields})
        updated_payment = payments_collection.find_one({"payment_id": int(payment_id)})
        return JsonResponse({"message": "Payment updated successfully", "payment": serialize_doc(updated_payment)}, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
@require_http_methods(["DELETE"])
def delete_payment(request, payment_id):
    try:
        result = payments_collection.delete_one({"payment_id": int(payment_id)})
        if result.deleted_count == 0:
            return JsonResponse({"error": "Payment not found"}, status=404)
        return JsonResponse({"message": "Payment deleted successfully"}, status=200)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
