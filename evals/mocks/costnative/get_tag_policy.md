{
  "rules": [
    {
      "accountIds": [],
      "requiredTagKeys": [
        "team",
        "environment"
      ],
      "allowedTagValues": [
        {
          "tagKey": "environment",
          "values": [
            "production",
            "staging",
            "development"
          ]
        }
      ]
    },
    {
      "provider": "aws",
      "accountIds": [
        "412345678901"
      ],
      "requiredTagKeys": [
        "cost-centre"
      ],
      "allowedTagValues": []
    }
  ]
}
