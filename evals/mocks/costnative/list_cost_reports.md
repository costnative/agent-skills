{
  "data": [
    {
      "name": "AWS by service",
      "id": "crp_sxVx3sov_ecffc_x5Do7_w",
      "dateRange": "thisMonth",
      "granularity": "day",
      "groupBy": [
        {
          "dimension": "serviceName"
        }
      ],
      "filter": "costs.provider = 'aws'",
      "settings": {
        "measure": "cost",
        "includeCredits": false
      },
      "chartType": "stackedBar"
    },
    {
      "name": "Kubernetes by namespace",
      "id": "crp_lM9oaFQf6zEyesElA3l2Bg",
      "dateRange": "last30Days",
      "granularity": "week",
      "groupBy": [
        {
          "dimension": "cluster"
        },
        {
          "dimension": "namespace"
        }
      ],
      "filter": "costs.provider = 'kubernetes'",
      "settings": {
        "measure": "cost",
        "includeCredits": false
      },
      "chartType": "bar"
    },
    {
      "name": "Cloud spend by provider",
      "id": "crp_n9XSTv-KDksqE4TBPRSO1Q",
      "dateRange": "last6Months",
      "granularity": "month",
      "groupBy": [
        {
          "dimension": "provider"
        }
      ],
      "settings": {
        "measure": "cost",
        "includeCredits": false
      },
      "chartType": "line"
    }
  ]
}
