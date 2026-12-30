{
  "workspace": {
    "id": "wsp_XG-lR2vXB7Ma_bvUomUv2w",
    "name": "Production",
    "currency": "USD",
    "timeZone": "Europe/Berlin",
    "connectionCount": 2,
    "createdAt": "2026-02-03T09:14:22Z"
  },
  "token": {
    "type": "workspace",
    "isAgentWriteAllowed": false,
    "writes": "Tools that create and change objects exist but are off here: an Owner can turn on “Let AI agents create and change objects” under Settings, Organization. Say so when the user asks for a change."
  },
  "measures": [
    "cost",
    "usage",
    "count"
  ],
  "costBases": [
    "effective",
    "billed",
    "list",
    "contracted"
  ],
  "groupByDimensions": [
    "provider",
    "providerName",
    "subAccount",
    "serviceName",
    "region",
    "resourceName",
    "chargeCategory",
    "tag",
    "virtualTag",
    "segment",
    "cluster",
    "namespace",
    "billingAccount",
    "serviceCategory"
  ],
  "connections": {
    "data": [
      {
        "id": "prv_3pQ8mZk1Tq2u9wLxV0aBcD",
        "name": "AWS production",
        "provider": "aws",
        "status": "active",
        "lastSyncAt": "2026-11-09T05:12:09Z",
        "lastSyncStatus": "completed"
      },
      {
        "id": "prv_Hk2lW9sXp4mQe7RtY1uIoP",
        "name": "Azure subscriptions",
        "provider": "azure",
        "status": "active",
        "lastSyncAt": "2026-11-09T04:58:41Z",
        "lastSyncStatus": "completed"
      }
    ]
  },
  "costReports": {
    "data": [
      {
        "id": "crp_sxVx3sov_ecffc_x5Do7_w",
        "name": "AWS by service"
      },
      {
        "id": "crp_lM9oaFQf6zEyesElA3l2Bg",
        "name": "Kubernetes by namespace"
      },
      {
        "id": "crp_n9XSTv-KDksqE4TBPRSO1Q",
        "name": "Cloud spend by provider"
      }
    ]
  },
  "dashboards": {
    "data": [
      {
        "id": "dsh_Qw3eR5tY7uI9oP1aS2dF4g",
        "name": "Monthly close"
      }
    ]
  },
  "segments": {
    "data": [
      {
        "id": "seg_Lk9jH7gF5dS3aP1oI2uY4t",
        "name": "Search / search / web / CC-410"
      },
      {
        "id": "seg_Vb3nM5qW7eR9tY1uI3oP5a",
        "name": "Platform / platform / shared / CC-100"
      }
    ]
  },
  "budgets": {
    "data": [
      {
        "id": "bud_NV-CyzxcdxxLw11DAfdoiQ",
        "name": "Cloud platform monthly",
        "status": "atRisk"
      },
      {
        "id": "bud_Q_5qXnzDccYpR8QUAMffvA",
        "name": "Cloud 2026",
        "status": "onTrack"
      },
      {
        "id": "bud_EvET3pC2qugvQGsJCapbZg",
        "name": "Search team",
        "status": "unknown"
      }
    ]
  },
  "costAlerts": {
    "data": [
      {
        "id": "alrt_Mn4bV6cX8zL0kJ2hG4fD6s",
        "name": "EC2 daily spend",
        "status": "firing"
      }
    ]
  },
  "businessMetrics": {
    "data": [
      {
        "id": "bmt_Pq2wE4rT6yU8iO0pA1sD3f",
        "name": "Active customers",
        "unit": "customer"
      }
    ]
  },
  "tagPolicy": {
    "rules": [
      {
        "accountIds": [],
        "requiredTagKeys": [
          "team",
          "environment"
        ]
      }
    ]
  },
  "callNext": [
    {
      "tool": "query_costs",
      "why": "the workspace's cost by any of groupByDimensions over a named range"
    }
  ]
}
