{
  "id": "alrt_Pq4Zt8YbWm1xRk6NvC0sJg",
  "name": "EC2 daily spend over 1,500",
  "connectionIds": [
    "prv_3pQ8mZk1Tq2u9wLxV0aBcD"
  ],
  "filter": "costs.service = 'Amazon Elastic Compute Cloud'",
  "type": "cost",
  "threshold": {
    "amount": "1500.00000000"
  },
  "condition": {
    "rollingDays": 1,
    "comparisonMode": "none",
    "direction": "increases",
    "measure": "cost"
  },
  "channelIds": [
    "app_Jk2LmN4pQr6StU8vWx0YzA"
  ],
  "evaluationIntervalMinutes": 60,
  "isEnabled": true,
  "isArchived": false,
  "status": "armed",
  "createdAt": "2026-11-06T09:45:27Z"
}
