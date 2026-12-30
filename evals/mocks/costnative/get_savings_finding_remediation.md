{
  "savingsFindingId": "sav__l3sH9_plJrc1V8-2jn6hw",
  "family": "kubernetes",
  "steps": [
    {
      "type": "manifest",
      "action": "setRequests",
      "text": "# Deployment/search-indexer in namespace search, container indexer\nresources:\n  requests:\n    cpu: 700m\n    memory: 2560Mi"
    }
  ],
  "undoSteps": [
    {
      "type": "manifest",
      "action": "setRequests",
      "text": "# Deployment/search-indexer in namespace search, container indexer\nresources:\n  requests:\n    cpu: 2000m\n    memory: 4096Mi"
    }
  ],
  "kubernetesRequests": {
    "cluster": "prod-eu-1",
    "namespace": "search",
    "type": "Deployment",
    "name": "search-indexer",
    "container": "indexer",
    "cpuRequest": {
      "current": "2000m",
      "recommended": "700m"
    },
    "memoryRequest": {
      "current": "4096Mi",
      "recommended": "2560Mi"
    }
  },
  "lastSeenAt": "2026-11-08T06:00:00Z"
}
