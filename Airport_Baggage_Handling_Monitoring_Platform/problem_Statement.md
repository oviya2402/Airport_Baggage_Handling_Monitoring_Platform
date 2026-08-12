# Problem Statement

## 1. Title
Airport Baggage Handling & Tracking Monitoring Platform

## 2. Domain
Aviation / Logistics Management

## 3. Who is the user?
1. Airport Admin (Monitors flights and overall baggage operations)
2. Ground Staff (Scans and updates baggage status at checkpoints)
3. Passenger (Tracks luggage status using baggage tag ID)

## 4. What problem are we solving?
Misplaced and delayed luggage in airports causes operational issues and passenger frustration. Manual updates lack real-time visibility. This platform provides a centralized system to track baggage status live across all checkpoints.

## 5. Proposed Solution
A web-based platform where ground staff update baggage status (Check-in, Security, Loaded, Arrived), admins monitor flight baggage status, and passengers search tracking info online.

## 6. Core Entities / Database Tables
1. Users (id, name, email, password, role)
2. Flights (id, flight_number, origin, destination, status)
3. Baggage (id, tag_number, passenger_name, flight_id, current_status)
4. Scan_Logs (id, baggage_id, checkpoint_location, timestamp)
5. Incidents (id, baggage_id, reported_by, status, description)

## 7. User Roles & Permissions
- Admin: Access to dashboard and flight management.
- Ground Staff: Access to baggage scan and status update form.
- Passenger: Access to baggage tracking search page.

## 8. Success Criteria
- Ground staff can update baggage status in a few seconds.
- Passengers can view real-time luggage status using a tag ID.

## 9. Out of Scope
- Hardware RFID scanner integration (simulated using web form input).
- Payment gateway for lost baggage claims.

## 10. Chosen Track
Python (FastAPI Framework)