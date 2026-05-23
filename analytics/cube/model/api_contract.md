# Cube.js API Contract

## Measures

- `DiagnosticAssessment.patientCount`
- `DiagnosticAssessment.avgScore`
- `ImagingWorkflow.roomUtilization`

## Dimensions

- `DiagnosticAssessment.serviceId`
- `DiagnosticAssessment.departmentId`
- `ImagingWorkflow.buildingId`
- `ImagingWorkflow.roomId`

## Drill-down Paths

1. department -> service
2. department -> building -> room
