{
  "data": [
    {
      "name": "Search team by tag",
      "id": "alr_Qe4rT6yU8iO0pA2sD4fG6h",
      "priority": 1,
      "isEnabled": true,
      "segmentName": "Search",
      "filter": "tags->>'team' = 'search'",
      "segmentId": "seg_Lk9jH7gF5dS3aP1oI2uY4t"
    },
    {
      "name": "Shared Kubernetes",
      "id": "alr_7K2mQ9xT4bW1nP8sR3vY6z",
      "priority": 2,
      "isEnabled": true,
      "segmentName": "Platform",
      "filter": "costs.namespace = 'kube-system'",
      "segmentId": "seg_Vb3nM5qW7eR9tY1uI3oP5a"
    }
  ]
}
