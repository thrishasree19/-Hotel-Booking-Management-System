from django.urls import path
from . import views

urlpatterns = [
    # Hotel Management
    path('hotels/add/', views.add_hotel, name='add_hotel'),
    path('hotels/', views.view_all_hotels, name='view_all_hotels'),
    path('hotels/update/<int:hotel_id>/', views.update_hotel, name='update_hotel'),
    path('hotels/delete/<int:hotel_id>/', views.delete_hotel, name='delete_hotel'),

    # Room Management
    path('rooms/add/', views.add_room, name='add_room'),
    path('rooms/', views.view_all_rooms, name='view_all_rooms'),
    path('rooms/update/<int:room_id>/', views.update_room, name='update_room'),
    path('rooms/delete/<int:room_id>/', views.delete_room, name='delete_room'),

    # Customer Management
    path('customers/add/', views.add_customer, name='add_customer'),
    path('customers/', views.view_all_customers, name='view_all_customers'),
    path('customers/update/<int:customer_id>/', views.update_customer, name='update_customer'),
    path('customers/delete/<int:customer_id>/', views.delete_customer, name='delete_customer'),

    # Booking Management
    path('bookings/add/', views.add_booking, name='add_booking'),
    path('bookings/', views.view_all_bookings, name='view_all_bookings'),
    path('bookings/update/<int:booking_id>/', views.update_booking, name='update_booking'),
    path('bookings/delete/<int:booking_id>/', views.delete_booking, name='delete_booking'),

    # Payment Management
    path('payments/add/', views.add_payment, name='add_payment'),
    path('payments/', views.view_all_payments, name='view_all_payments'),
    path('payments/update/<int:payment_id>/', views.update_payment, name='update_payment'),
    path('payments/delete/<int:payment_id>/', views.delete_payment, name='delete_payment'),
]
