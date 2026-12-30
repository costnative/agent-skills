{
  "id": "crp_Hb7Qe2tLkV0sZ9mYw4RcXg",
  "name": "EC2 by region",
  "chartType": "stackedBar",
  "chartAxis": "date",
  "chartValues": "amount",
  "granularity": "day",
  "dateRange": "last30Days",
  "filter": "costs.provider = 'aws' AND costs.service = 'Amazon Elastic Compute Cloud'",
  "groupBy": [
    {
      "dimension": "region"
    }
  ],
  "settings": {
    "costBasis": "effective",
    "includeCredits": false,
    "includeRefunds": false,
    "includeTax": true,
    "showForecast": false,
    "comparison": {
      "mode": "previousPeriod"
    },
    "measure": "cost"
  },
  "createdAt": "2026-11-06T09:20:11Z",
  "isBuiltIn": false
}
