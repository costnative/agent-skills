{
  "id": "crp_sxVx3sov_ecffc_x5Do7_w",
  "name": "AWS by service",
  "chartType": "stackedBar",
  "chartAxis": "date",
  "chartValues": "amount",
  "granularity": "day",
  "dateRange": "thisMonth",
  "filter": "costs.provider = 'aws'",
  "groupBy": [
    {
      "dimension": "serviceName"
    }
  ],
  "settings": {
    "costBasis": "effective",
    "includeCredits": false,
    "includeRefunds": false,
    "includeTax": true,
    "showForecast": true,
    "comparison": {
      "mode": "previousPeriod"
    },
    "measure": "cost"
  },
  "createdAt": "2026-03-11T10:02:41Z",
  "isBuiltIn": false,
  "updatedAt": "2026-11-06T09:25:40Z"
}
