{
  "results": [
    {
      "title": "Connect Google Cloud (GCP)",
      "heading": "Connect with Terraform",
      "url": "https://docs.costnative.com/connect/google-cloud#connect-with-terraform",
      "excerpt": "With the Costnative Terraform provider, the whole connection is one apply. The `costnative_provider_trust_identity` resource returns the service account's `service_account_email`, the `costnative/cost-access/google` module grants it the role on the dataset, and the module's `credentials` output feeds…"
    },
    {
      "title": "Terraform",
      "heading": "Manage objects",
      "url": "https://docs.costnative.com/developers/terraform#manage-objects",
      "excerpt": "| Resource | What it manages | |---|---| | `costnative_workspace` | A workspace, its currency settings, time zone and automatic syncing | | `costnative_connection` | A connection to a cloud account | | `costnative_workspace_connection` | A connection enabled in a workspace, and which of its…"
    },
    {
      "title": "Terraform",
      "heading": "Bring existing objects under Terraform",
      "url": "https://docs.costnative.com/developers/terraform#bring-existing-objects-under-terraform",
      "excerpt": "An object made in the product, or through the Public API, can be managed by Terraform without recreating it. Write its `resource` block first, then import it by ID with `terraform import` or an `import` block: ```bash terraform import costnative_cost_report.by_service crp_4d5e6f ``` ```hcl import…"
    },
    {
      "title": "Budgets",
      "heading": "Before you start",
      "url": "https://docs.costnative.com/planning/budgets#before-you-start",
      "excerpt": "- Creating, editing and deleting budgets needs the Editor team role in a workspace your team can edit. Every team role can view them. - A budget measures the cost, or the usage, of the connections the workspace uses; see Manage connections."
    }
  ]
}
