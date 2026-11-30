# Dental Atelier DCMS — API Specification

## Base URL

```
/api/v1/
```

## Authentication

### POST /auth/login
Login with email and password. Returns access + refresh tokens.

### POST /auth/refresh
Rotate refresh token. Returns new token pair.

### POST /auth/logout
Revoke refresh token.

### GET /auth/me
Get current authenticated user info.

## Patients

### GET /patients
List patients (requires `patients:read` permission).

### GET /patients/{id}
Get patient details.

### POST /patients
Create patient (planned).

### PATCH /patients/{id}
Update patient (planned).

## Doctors

### GET /doctors
List doctors (requires `doctors:read` permission).

## Appointments

### GET /appointments
List appointments (requires `appointments:read` permission).

### POST /appointments
Create appointment with conflict checking.
Returns 409 if doctor already has an overlapping appointment.

## Medical Records

### GET /patients/{id}/medical-records
List medical record versions (requires `medical:read` permission).
Returns all versions in descending order.

### POST /patients/{id}/medical-records
Create new medical record version (append-only).
Requires `medical:write` permission.
Includes diagnoses and tooth states with surfaces.

## Odontogram

### GET /patients/{id}/odontogram
Get patient's dental chart (FDI notation, 32 teeth).

## Treatment Plans

### GET /patients/{id}/treatment-plans
List treatment plans for patient.

### POST /patients/{id}/treatment-plans
Create treatment plan.

## Public Booking

### POST /public/booking
Submit booking request from public website.
Rate-limited. Requires consent version and hash.
Returns 202 Accepted with reference UUID.

## Integrations

### POST /integrations/gbdfl/lookup
Look up person by IIN via GBD FL provider.
Currently uses MockGBDFLProvider (returns demo data).
Real integration requires official government access.

## System

### GET /health
Health check endpoint. Returns service status.

## Response Format

All errors follow:
```json
{
  "detail": "Error description"
}
```

## Pagination (planned)

```
?page=1&per_page=20&sort_by=created_at&sort_order=desc
```

## Status Codes

| Code | Usage |
|------|-------|
| 200 | Success |
| 201 | Created |
| 202 | Accepted (async processing) |
| 400 | Validation error |
| 401 | Authentication required |
| 403 | Permission denied |
| 404 | Not found |
| 409 | Conflict (double booking) |
| 429 | Rate limited |
| 503 | Service unavailable |
