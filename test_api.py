import json
import urllib.request
import urllib.error
import sys

BASE_URL = "http://127.0.0.1:8001"

def make_request(path, method="GET", data=None):
    url = f"{BASE_URL}{path}"
    headers = {"Content-Type": "application/json"}
    req_data = json.dumps(data).encode("utf-8") if data else None
    
    req = urllib.request.Request(url, data=req_data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as response:
            status = response.status
            body = response.read().decode("utf-8")
            return status, json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        try:
            err_json = json.loads(body)
        except:
            err_json = {"error": body}
        return e.code, err_json
    except Exception as e:
        return 0, {"error": str(e)}

def run_tests():
    print("Starting CRUD API Verification tests...")
    
    # ----------------------------------------------------
    # 1. HOTEL MODULE
    # ----------------------------------------------------
    print("\n--- Testing Hotel CRUD ---")
    hotel_data = {
        "hotel_id": 999,
        "hotel_name": "Test Grand Palace",
        "location": "Test MG Road",
        "city": "Test Bangalore",
        "rating": 4.8,
        "contact": "1234567890",
        "email": "test@grandpalace.com"
    }
    
    # Clean up previous runs if any
    make_request("/hotels/delete/999/", "DELETE")
    
    # POST
    status, res = make_request("/hotels/add/", "POST", hotel_data)
    print(f"POST /hotels/add/ -> Status: {status}, Response: {res}")
    assert status == 201, "Hotel creation failed"
    
    # GET
    status, res = make_request("/hotels/", "GET")
    print(f"GET /hotels/ -> Status: {status}, Hotels Count: {len(res)}")
    assert status == 200, "Hotel retrieval failed"
    assert any(h["hotel_id"] == 999 for h in res), "Created hotel not found in list"
    
    # PUT
    update_hotel_data = {"hotel_name": "Updated Test Grand Palace", "rating": 4.9}
    status, res = make_request("/hotels/update/999/", "PUT", update_hotel_data)
    print(f"PUT /hotels/update/999/ -> Status: {status}, Response: {res}")
    assert status == 200, "Hotel update failed"
    assert res["hotel"]["hotel_name"] == "Updated Test Grand Palace", "Hotel name not updated"
    
    # ----------------------------------------------------
    # 2. ROOM MODULE
    # ----------------------------------------------------
    print("\n--- Testing Room CRUD ---")
    room_data = {
        "room_id": 888,
        "hotel_name": "Updated Test Grand Palace",
        "room_number": 302,
        "room_type": "Deluxe",
        "price": 4500,
        "capacity": 3,
        "status": "Available"
    }
    make_request("/rooms/delete/888/", "DELETE")
    
    # POST
    status, res = make_request("/rooms/add/", "POST", room_data)
    print(f"POST /rooms/add/ -> Status: {status}, Response: {res}")
    assert status == 201, "Room creation failed"
    
    # GET
    status, res = make_request("/rooms/", "GET")
    print(f"GET /rooms/ -> Status: {status}, Rooms Count: {len(res)}")
    assert status == 200, "Rooms retrieval failed"
    
    # PUT
    update_room_data = {"price": 4800, "status": "Available"}
    status, res = make_request("/rooms/update/888/", "PUT", update_room_data)
    print(f"PUT /rooms/update/888/ -> Status: {status}, Response: {res}")
    assert status == 200, "Room update failed"
    assert res["room"]["price"] == 4800, "Room price not updated"

    # ----------------------------------------------------
    # 3. CUSTOMER MODULE
    # ----------------------------------------------------
    print("\n--- Testing Customer CRUD ---")
    customer_data = {
        "customer_id": 777,
        "full_name": "Test Customer",
        "email": "testcust@gmail.com",
        "phone": "9998887776",
        "city": "Test Hyderabad",
        "address": "Test Colony"
    }
    make_request("/customers/delete/777/", "DELETE")
    
    # POST
    status, res = make_request("/customers/add/", "POST", customer_data)
    print(f"POST /customers/add/ -> Status: {status}, Response: {res}")
    assert status == 201, "Customer creation failed"
    
    # GET
    status, res = make_request("/customers/", "GET")
    print(f"GET /customers/ -> Status: {status}, Customers Count: {len(res)}")
    assert status == 200, "Customer retrieval failed"
    
    # PUT
    update_customer_data = {"phone": "1112223334"}
    status, res = make_request("/customers/update/777/", "PUT", update_customer_data)
    print(f"PUT /customers/update/777/ -> Status: {status}, Response: {res}")
    assert status == 200, "Customer update failed"
    assert res["customer"]["phone"] == "1112223334", "Customer phone not updated"

    # ----------------------------------------------------
    # 4. BOOKING MODULE
    # ----------------------------------------------------
    print("\n--- Testing Booking CRUD ---")
    booking_data = {
        "booking_id": 666,
        "customer_name": "Test Customer",
        "hotel_name": "Updated Test Grand Palace",
        "room_number": 302,
        "check_in": "2026-08-01",
        "check_out": "2026-08-03",
        "total_amount": 9600,
        "booking_status": "Pending"
    }
    make_request("/bookings/delete/666/", "DELETE")
    
    # POST
    status, res = make_request("/bookings/add/", "POST", booking_data)
    print(f"POST /bookings/add/ -> Status: {status}, Response: {res}")
    assert status == 201, "Booking creation failed"
    
    # Verify room status updated to Booked
    status, res = make_request("/rooms/", "GET")
    test_room = next((r for r in res if r["room_id"] == 888), None)
    print(f"Verify Room 302 Status -> Room Found: {test_room is not None}, Room Status: {test_room.get('status') if test_room else 'N/A'}")
    assert test_room and test_room["status"] == "Booked", "Room status did not update to Booked upon booking"
    
    # GET
    status, res = make_request("/bookings/", "GET")
    print(f"GET /bookings/ -> Status: {status}, Bookings Count: {len(res)}")
    assert status == 200, "Bookings retrieval failed"
    
    # PUT
    update_booking_data = {"booking_status": "Confirmed"}
    status, res = make_request("/bookings/update/666/", "PUT", update_booking_data)
    print(f"PUT /bookings/update/666/ -> Status: {status}, Response: {res}")
    assert status == 200, "Booking update failed"
    assert res["booking"]["booking_status"] == "Confirmed", "Booking status not updated"

    # ----------------------------------------------------
    # 5. PAYMENT MODULE
    # ----------------------------------------------------
    print("\n--- Testing Payment CRUD ---")
    payment_data = {
        "payment_id": 555,
        "booking_id": 666,
        "customer_name": "Test Customer",
        "amount": 9600,
        "payment_method": "UPI",
        "payment_status": "Success"
    }
    make_request("/payments/delete/555/", "DELETE")
    
    # POST
    status, res = make_request("/payments/add/", "POST", payment_data)
    print(f"POST /payments/add/ -> Status: {status}, Response: {res}")
    assert status == 201, "Payment creation failed"
    
    # GET
    status, res = make_request("/payments/", "GET")
    print(f"GET /payments/ -> Status: {status}, Payments Count: {len(res)}")
    assert status == 200, "Payments retrieval failed"
    
    # PUT
    update_payment_data = {"payment_status": "Success"}
    status, res = make_request("/payments/update/555/", "PUT", update_payment_data)
    print(f"PUT /payments/update/555/ -> Status: {status}, Response: {res}")
    assert status == 200, "Payment update failed"

    # ----------------------------------------------------
    # CLEANUP TEARDOWN
    # ----------------------------------------------------
    print("\n--- Teardown Test Records ---")
    for delete_path in ["/payments/delete/555/", "/bookings/delete/666/", "/customers/delete/777/", "/rooms/delete/888/", "/hotels/delete/999/"]:
        status, res = make_request(delete_path, "DELETE")
        print(f"DELETE {delete_path} -> Status: {status}")
        assert status == 200, f"Cleanup delete failed for {delete_path}"
        
    print("\nALL 20 CRUD API ENDPOINTS VERIFIED SUCCESSFULLY!")

if __name__ == "__main__":
    run_tests()
