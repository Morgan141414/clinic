# Dental Clinical Workspace — redesign plan

## Current baseline

The project already has versioned medical-record storage (`medical_record_versions`, `tooth_states`, `tooth_surface_states`) and protected FastAPI endpoints for reading and creating versions. The previous frontend had no clinical workspace route; the existing patient-facing selector is intentionally kept separate.

## First vertical slice delivered

- New CRM route: `/admin/clinical-workspace` and `/admin/clinical-workspace/:patientId`.
- Patient header with identity, age, phone, card identifier and last medical-record change.
- Central measured SVG odontogram from the MIT `react-advanced-odontogram` package.
- FDI numbering, multi-tooth selection and a focused clinical context panel.
- Explicit tooth status, surface selection, clinician note and save state.
- Tabs for odontogram, treatment plan, history, documents and images.
- Save action creates an immutable medical-record version through the existing API.
- No diagnosis is inferred from patient intake; diagnosis fields remain clinician-controlled.

## Next implementation slices

1. Connect patient list and real patient navigation.
2. Persist per-surface clinical findings and treatment-plan items through dedicated endpoints.
3. Add milk/mixed dentition mode and patient-specific chart hydration.
4. Add audit-event detail and document storage with private signed URLs.
5. Add Playwright coverage for selection, save, history and responsive layouts.

## UI rules

- The odontogram is the primary workspace, not a narrow side widget.
- The chart library's optional side panel is hidden inside the host context panel to avoid nested scroll and duplicate controls.
- Clinical history is append-only; corrections create a new version.
- Colors are supported by labels and a legend, never used as the only semantic signal.
