{
  "data": [
    {
      "anomalyDate": "2026-11-02",
      "id": "ano_QMU5ekzu9WhvimCT_hzXHg",
      "severity": "high",
      "serviceName": "Amazon Elastic Compute Cloud",
      "actualCost": "978.61000000",
      "expectedCost": "412.37000000",
      "currency": "USD",
      "type": "spike",
      "status": "open",
      "connectionId": "prv_3pQ8mZk1Tq2u9wLxV0aBcD",
      "deviationPercent": 137.31,
      "region": "us-east-1",
      "resourceContributors": [
        {
          "accountId": "210987654321",
          "resourceId": "i-0c7f3a91d2e4b5a60",
          "increase": "188.40000000"
        },
        {
          "accountId": "210987654321",
          "resourceId": "i-0c7f3a91d2e4b5a61",
          "increase": "176.95000000"
        },
        {
          "accountId": "210987654321",
          "resourceId": "i-0c7f3a91d2e4b5a62",
          "increase": "171.10000000"
        }
      ],
      "skuContributors": [
        {
          "sku": "USE1-BoxUsage:c7i.4xlarge",
          "increase": "498.20000000"
        },
        {
          "sku": "USE1-EBS:VolumeUsage.gp3",
          "increase": "41.30000000"
        },
        {
          "sku": "USE1-DataTransfer-Regional-Bytes",
          "increase": "18.75000000"
        }
      ],
      "attributedSku": "USE1-BoxUsage:c7i.4xlarge",
      "description": "Amazon Elastic Compute Cloud cost in us-east-1 rose well above its 30-day baseline.",
      "workspaceId": "wsp_XG-lR2vXB7Ma_bvUomUv2w"
    },
    {
      "anomalyDate": "2026-10-21",
      "id": "ano_rSOyZm86onYq3OykAnEZlA",
      "severity": "low",
      "serviceName": "Virtual Machines",
      "actualCost": "1395.50000000",
      "expectedCost": "1081.40000000",
      "currency": "AED",
      "type": "spike",
      "status": "acknowledged",
      "connectionId": "prv_Hk2lW9sXp4mQe7RtY1uIoP",
      "deviationPercent": 29.05,
      "region": "uaenorth",
      "resourceContributors": [
        {
          "accountId": "5f2a7c1e-3b9d-4e8a-a6c0-1d2e3f4a5b6c",
          "resourceId": "/subscriptions/5f2a7c1e-3b9d-4e8a-a6c0-1d2e3f4a5b6c/resourceGroups/rg-batch/providers/Microsoft.Compute/virtualMachines/vm-batch-07",
          "increase": "244.10000000"
        }
      ],
      "skuContributors": [
        {
          "sku": "D8s v5",
          "increase": "251.30000000"
        }
      ],
      "attributedResourceId": "/subscriptions/5f2a7c1e-3b9d-4e8a-a6c0-1d2e3f4a5b6c/resourceGroups/rg-batch/providers/Microsoft.Compute/virtualMachines/vm-batch-07",
      "description": "Virtual Machines cost in uaenorth rose above its 30-day baseline.",
      "workspaceId": "wsp_XG-lR2vXB7Ma_bvUomUv2w"
    }
  ]
}
