{
  "currency": "USD",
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
  "cost": "312.50000000",
  "slotHours": 410.0,
  "tebibytesBilled": 50.0,
  "computeIntensity": 8.2,
  "durationMs": 912000,
  "live": {
    "outcome": "read",
    "statement": "CREATE TABLE shop.orders_daily AS SELECT * FROM shop.orders JOIN shop.order_items USING (order_id)",
    "tables": [
      {
        "projectId": "acme-analytics",
        "dataset": "shop",
        "table": "orders"
      },
      {
        "projectId": "acme-analytics",
        "dataset": "shop",
        "table": "order_items"
      }
    ],
    "hasOtherTables": false,
    "stages": [
      {
        "name": "S00: Input",
        "slotMs": 216000000,
        "recordsRead": 5200000000,
        "recordsWritten": 5200000000,
        "shuffleBytes": 880000000000
      },
      {
        "name": "S02: Join+",
        "slotMs": 1260000000,
        "recordsRead": 5900000000,
        "recordsWritten": 5200000000,
        "shuffleBytes": 0
      }
    ]
  }
}
