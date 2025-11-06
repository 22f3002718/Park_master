from celery import shared_task
import time
import datetime
import csv
from application.models import User, Reservation, ParkingLot, ParkingSpot
from flask import current_app
from .utils import format_report
from .mail import send_email
import requests


@shared_task(ignore_results=False, name="download_csv_report")
def csv_report(user_id):
    """Generate CSV report of user's parking history."""
    user = User.query.get(user_id)
    if not user:
        return f"User with ID {user_id} not found."

    # Generate filename
    timestamp = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
    csv_file_name = f"parking_history_{timestamp}.csv"

    with open(f'static/{csv_file_name}', 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['Reservation ID', 'Parking Lot', 'Spot Number', 'Address',
                         'Parking Time', 'Leaving Time', 'Duration (hours)', 'Cost', 'Status', 'Remarks'])

        for reservation in user.reservations:
            spot = ParkingSpot.query.get(reservation.spot_id)
            lot = ParkingLot.query.get(spot.parking_lot_id) if spot else None

            parking_time = reservation.parking_timestamp.strftime('%Y-%m-%d %H:%M:%S') if reservation.parking_timestamp else ''
            leaving_time = reservation.leaving_timestamp.strftime('%Y-%m-%d %H:%M:%S') if reservation.leaving_timestamp else 'N/A'

            duration = ''
            if reservation.leaving_timestamp and reservation.parking_timestamp:
                duration_seconds = (reservation.leaving_timestamp - reservation.parking_timestamp).total_seconds()
                duration = round(duration_seconds / 3600, 2)

            writer.writerow([
                reservation.id,
                lot.prime_location_name if lot else 'N/A',
                spot.spot_number if spot else 'N/A',
                lot.address if lot else 'N/A',
                parking_time,
                leaving_time,
                duration,
                reservation.parking_cost,
                reservation.status,
                reservation.remarks or ''
            ])

    return csv_file_name


@shared_task(ignore_results=False, name="monthly_report")
def monthly_report():
    """Send monthly parking activity report to all users."""
    users = User.query.all()

    for user in users[1:]:  # Skip admin
        user_data = {
            'username': user.username,
            'email': user.email,
            'reservations': []
        }

        total_cost = 0
        total_reservations = 0
        lot_usage = {}

        for reservation in user.reservations:
            spot = ParkingSpot.query.get(reservation.spot_id)
            lot = ParkingLot.query.get(spot.parking_lot_id) if spot else None

            if not lot:
                continue

            lot_name = lot.prime_location_name
            lot_usage[lot_name] = lot_usage.get(lot_name, 0) + 1

            if reservation.status == 'completed':
                total_cost += reservation.parking_cost
                total_reservations += 1

            reservation_data = {
                'parking_lot': lot_name,
                'spot_number': spot.spot_number if spot else 'N/A',
                'parking_time': reservation.parking_timestamp.strftime("%Y-%m-%d %H:%M"),
                'leaving_time': reservation.leaving_timestamp.strftime("%Y-%m-%d %H:%M") if reservation.leaving_timestamp else 'N/A',
                'cost': reservation.parking_cost,
                'status': reservation.status
            }

            user_data['reservations'].append(reservation_data)

        user_data['total_reservations'] = total_reservations
        user_data['total_cost'] = '{:.2f}'.format(total_cost)
        user_data['most_used_lot'] = max(lot_usage.items(), key=lambda x: x[1])[0] if lot_usage else 'N/A'

        message = format_report('templates/mail_details.html', user_data)

        send_email(
            user.email,
            subject="Monthly Parking Activity Report - ParkMaster",
            message=message,
            content="html"
        )

    return "Monthly reports sent"


@shared_task(ignore_results=False, name="daily_parking_reminder")
def daily_parking_reminder():
    """Send daily reminder to users with active reservations."""
    webhook_url = "https://chat.googleapis.com/v1/spaces/AAQAXdZyERo/messages?key=AIzaSyDdI0hCZtE6vySjMm-WEfRq3CPzqKqqsHI&token=zk2_YAZXdNF7LMSQVw9qEI_lQ9TCwqGI8oogz3v-4w8"

    users = User.query.all()
    for user in users[1:]:  # Skip admin
        # Find active reservations (reserved or occupied)
        active_reservations = Reservation.query.filter(
            Reservation.user_id == user.id,
            Reservation.status.in_(['reserved', 'occupied'])
        ).all()

        if not active_reservations:
            continue

        reservation_details = []
        for res in active_reservations:
            spot = ParkingSpot.query.get(res.spot_id)
            lot = ParkingLot.query.get(spot.parking_lot_id) if spot else None
            reservation_details.append(
                f"- {lot.prime_location_name if lot else 'N/A'} (Spot #{spot.spot_number if spot else 'N/A'}) - Status: {res.status}"
            )

        reservation_list = "\n".join(reservation_details)

        text = f"""Hi {user.username},

You have active parking reservations!

{reservation_list}

Don't forget to release your parking spot when you leave."""

        try:
            # Send via Google Chat webhook
            requests.post(
                webhook_url,
                headers={"Content-Type": "application/json"},
                json={"text": text}
            )
        except Exception as e:
            print(f"Failed to send reminder to {user.username}: {e}")

        # Also send email
        try:
            send_email(
                user.email,
                subject="Daily Parking Reminder - ParkMaster",
                message=text,
                content="plain"
            )
        except Exception as e:
            print(f"Failed to send email to {user.username}: {e}")

    return "Daily reminders sent to users with active reservations."
