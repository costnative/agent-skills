{
  "data": [
    {
      "job": {
        "projectId": "acme-analytics",
        "location": "US",
        "jobId": "job_orders_20261103",
        "createdAt": "2026-11-03T04:10:00Z",
        "statementType": "CREATE_TABLE_AS_SELECT",
        "isOnReservation": false,
        "isCacheHit": false,
        "labels": {
          "nodeId": "model_acme_orders"
        }
      },
      "jobCount": 1,
      "cost": "312.50000000",
      "jobWithoutCostCount": 0,
      "slotHours": 410.0,
      "tebibytesBilled": 50.0,
      "computeIntensity": 8.2,
      "durationMs": 912000
    },
    {
      "job": {
        "projectId": "acme-analytics",
        "location": "US",
        "jobId": "job_sessions_20261103",
        "createdAt": "2026-11-03T04:40:00Z",
        "statementType": "SELECT",
        "isOnReservation": false,
        "isCacheHit": false,
        "errorReason": "stopped",
        "labels": {}
      },
      "jobCount": 1,
      "cost": "43.75000000",
      "jobWithoutCostCount": 0,
      "slotHours": 1260.0,
      "tebibytesBilled": 7.0,
      "computeIntensity": 180.0,
      "durationMs": 3600000
    }
  ],
  "meta": {
    "currency": "USD",
    "isTruncated": false,
    "total": {
      "jobCount": 2,
      "cost": "356.25000000",
      "jobWithoutCostCount": 0
    },
    "failedOrStopped": {
      "jobCount": 1,
      "cost": "43.75000000",
      "jobWithoutCostCount": 0
    },
    "unmatchedCost": "18.20000000",
    "unconverted": [],
    "projects": [
      {
        "projectId": "acme-analytics",
        "location": "US",
        "outcome": "collected",
        "collectedAt": "2026-11-04T03:00:00Z"
      }
    ]
  }
}
