cube(`DiagnosticAssessment`, {
  sql: `SELECT * FROM analytics.gold_avg_score_by_service`,

  measures: {
    patientCount: {
      sql: `service_id`,
      type: `countDistinct`,
      title: `PatientCount`
    },
    avgScore: {
      sql: `avg_score`,
      type: `avg`,
      title: `AvgScore`
    }
  },

  dimensions: {
    serviceId: {
      sql: `service_id`,
      type: `string`
    },
    departmentId: {
      sql: `department_id`,
      type: `string`
    }
  }
});
