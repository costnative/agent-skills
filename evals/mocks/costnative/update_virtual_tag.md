{
  "id": "vtg_Rt5yU7iO9pA1sD3fG5hJ7k",
  "key": "team",
  "description": "The owning team, from tags and accounts",
  "defaultValue": "unowned",
  "providerTagKeys": [
    "team",
    "Team"
  ],
  "rules": [
    {
      "value": "platform",
      "filter": "costs.service = 'Amazon Elastic Kubernetes Service'"
    },
    {
      "value": "data",
      "filter": "costs.service = 'Amazon Redshift'"
    }
  ],
  "valueMappings": [],
  "createdAt": "2026-12-10T09:05:00Z",
  "updatedAt": "2026-12-10T09:30:00Z"
}
