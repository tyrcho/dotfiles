# Copy to ~/.config/repos/projects.tfvars, which stays private.
projects = {
  my-app = {
    description   = "What it does"
    import_github = true # drop this line to create the GitHub repo
    # import_gitlab = "me/my-app"
    # pages_domain  = "my-app.example.com"
    # runner_ids    = [12345]
    # status_token  = true
  }
}
