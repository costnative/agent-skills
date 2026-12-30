{
  "title": "Connect Google Cloud (GCP)",
  "url": "https://docs.costnative.com/connect/google-cloud#connect-with-terraform",
  "description": "Connect a Google Cloud billing account by granting read access to its BigQuery billing export, with Cloud Shell, in the console or with Terraform.",
  "markdown": "### Connect with Terraform\n\nWith the Costnative Terraform provider, the whole connection is one apply. The\n`costnative_provider_trust_identity` resource returns the service account's `service_account_email`, the\n`costnative/cost-access/google` module grants it the role on the dataset, and the module's\n`credentials` output feeds `costnative_connection`:\n\n```hcl\nterraform {\n  required_providers {\n    google = {\n      source = \"hashicorp/google\"\n    }\n    costnative = {\n      source  = \"costnative/costnative\"\n      version = \"~> 0.1.0\"\n    }\n  }\n}\n\nprovider \"google\" {\n  project = \"<project holding the export>\"\n}\n\nprovider \"costnative\" {}\n\nresource \"costnative_provider_trust_identity\" \"this\" {\n  provider_key = \"gcp\"\n}\n\nmodule \"costnative_gcp\" {\n  source  = \"costnative/cost-access/google\"\n  version = \"~> 0.1.0\"\n\n  project_id            = \"<project holding the export>\"\n  billing_dataset_id    = \"<export dataset>\"\n  billing_account_id    = \"012345-ABCDEF-678901\"\n  service_account_email = costnative_provider_trust_identity.this.service_account_email\n\n  # Optional: the projects whose cost recommendations Savings lists, or the numeric IDs of folders\n  # or the organization whose projects it lists.\n  recommender_project_ids     = [\"<project>\", \"<another project>\"]\n  recommender_folder_ids      = []\n  recommender_organization_id = null\n\n  # Optional: also find idle GKE clusters on those projects, folders or organization.\n  grant_idle_resources = true\n\n  # Optional: the Carbon Footprint export's dataset, in the same project.\n  carbon_dataset_id = \"<carbon footprint dataset>\"\n\n  # Optional: the committed use discount metadata export's dataset, in the same project.\n  cud_dataset_id = \"<committed use discount dataset>\"\n\n  # Optional: the projects whose Cloud Monitoring metrics business metrics read, or a scoping project.\n  monitoring_project_ids = [\"<project>\"]\n\n  # Optional: the projects whose BigQuery jobs Costnative reads, each with the locations they run in.\n  job_projects = {\n    \"analytics-prod\" = [\"US\", \"europe-west3\"]\n  }\n}\n\nresource \"costnative_connection\" \"gcp\" {\n  provider_key = \"gcp\"\n  name         = \"Google Cloud\"\n  credentials  = module.costnative_gcp.credentials\n  settings     = module.costnative_gcp.settings\n}\n```\n\nSet `COSTNATIVE_TERRAFORM_TOKEN` to an organization token with **Manage connections** (`manageConnections`) and **View connections** (`viewConnections`) before you apply. [Create a token](/developers/terraform#create-a-token) has the steps, and the [provider's Registry page](https://registry.terraform.io/providers/costnative/costnative/latest/docs) lists its settings.\n\n`credentials` carries the billing account ID, the project and the dataset, the same three values the\ndialog asks for. `settings` is empty unless you set one of the inputs that fill it:\n\n| Module input | What it grants, and what it sets |\n|---|---|\n| `billing_dataset_id` | **BigQuery Data Viewer** on the billing export's dataset |\n| `carbon_dataset_id` | **BigQuery Data Viewer** on that dataset, and the setting `carbon_dataset` |\n| `cud_dataset_id` | **BigQuery Data Viewer** on that dataset, and the setting `cud_dataset` |\n| `recommender_project_ids` | The three Recommender roles on each project |\n| `recommender_folder_ids`, `recommender_organization_id` | The three Recommender roles on folders or the organization instead of each project, so projects created under them later are covered too |\n| `grant_idle_resources` | `true` adds the GKE role wherever those three go |\n| `monitoring_project_ids` | **Monitoring Viewer** on each project you list, and on no folder or organization |\n| `job_projects` | **BigQuery Resource Viewer** on each project you name, and on no folder or organization, and the setting `job_projects` |\n\nCostnative reads recommendations only for the projects in the billing export's recent cost rows,\nwhichever way the roles are granted.\n\nA new grant takes a little while to apply, so `costnative_connection` retries for up to three minutes\nwhile Costnative reports the dataset as not shared yet.\n\nFor [your organization's policies](/connect/google-cloud/organization-policies), the\n`costnative_provider_trust_identity` resource also returns the two IDs:\n\n```hcl\noutput \"google_organization_id\" {\n  value = costnative_provider_trust_identity.this.google_organization_id\n}\n\noutput \"directory_customer_id\" {\n  value = costnative_provider_trust_identity.this.directory_customer_id\n}\n```\n\n",
  "sections": [
    {
      "heading": "Prerequisites",
      "url": "https://docs.costnative.com/connect/google-cloud#prerequisites"
    },
    {
      "heading": "Prepare Google Cloud",
      "url": "https://docs.costnative.com/connect/google-cloud#prepare-google-cloud"
    },
    {
      "heading": "Connect",
      "url": "https://docs.costnative.com/connect/google-cloud#connect"
    },
    {
      "heading": "Connect in the console",
      "url": "https://docs.costnative.com/connect/google-cloud#connect-in-the-console"
    },
    {
      "heading": "Connect with Terraform",
      "url": "https://docs.costnative.com/connect/google-cloud#connect-with-terraform"
    },
    {
      "heading": "Check the result",
      "url": "https://docs.costnative.com/connect/google-cloud#check-the-result"
    },
    {
      "heading": "Data and freshness",
      "url": "https://docs.costnative.com/connect/google-cloud#data-and-freshness"
    },
    {
      "heading": "How Costnative connects",
      "url": "https://docs.costnative.com/connect/google-cloud#how-costnative-connects"
    },
    {
      "heading": "Update or disconnect",
      "url": "https://docs.costnative.com/connect/google-cloud#update-or-disconnect"
    }
  ]
}
