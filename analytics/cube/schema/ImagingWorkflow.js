cube(`ImagingWorkflow`, {
  sql: `SELECT * FROM analytics.gold_room_utilization`,

  measures: {
    roomUtilization: {
      sql: `checkins`,
      type: `sum`,
      title: `RoomUtilization`
    }
  },

  dimensions: {
    departmentId: {
      sql: `department_id`,
      type: `string`
    },
    buildingId: {
      sql: `building_id`,
      type: `string`
    },
    roomId: {
      sql: `room_id`,
      type: `string`
    }
  }
});
