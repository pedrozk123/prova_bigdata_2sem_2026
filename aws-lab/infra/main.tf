resource "terraform_data" "bucket" {
  input = {
    bucket_name = var.bucket_name
    region      = "us-east-1"
  }

  triggers_replace = var.bucket_name

  provisioner "local-exec" {
    interpreter = ["PowerShell", "-Command"]

    command = <<-EOT
      aws s3api create-bucket --bucket ${self.input.bucket_name} --region ${self.input.region}
      if ($LASTEXITCODE -ne 0) { exit 1 }

      aws s3api put-public-access-block --bucket ${self.input.bucket_name} --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
      if ($LASTEXITCODE -ne 0) { exit 1 }
    EOT
  }

  provisioner "local-exec" {
    when        = destroy
    interpreter = ["PowerShell", "-Command"]

    command = <<-EOT
      aws s3 rb s3://${self.input.bucket_name} --force --region ${self.input.region}
      if ($LASTEXITCODE -ne 0) { exit 1 }
    EOT
  }
}

resource "aws_glue_catalog_database" "catalogo" {
  name = "${var.project_name}_catalogo"
}

resource "aws_glue_job" "etl" {
  name              = "${var.project_name}-etl"
  role_arn          = var.lab_role_arn
  glue_version      = "4.0"
  worker_type       = var.worker_type
  number_of_workers = var.number_of_workers
  timeout           = 20
  max_retries       = 0

  command {
    name            = "glueetl"
    script_location = "s3://${var.bucket_name}/scripts/etl.py"
    python_version  = "3"
  }

  default_arguments = {
    "--job-language"                     = "python"
    "--enable-metrics"                   = "true"
    "--enable-continuous-cloudwatch-log" = "true"
    "--TempDir"                          = "s3://${var.bucket_name}/temp/"
    "--input"                            = "s3://${var.bucket_name}/raw/"
    "--output"                           = "s3://${var.bucket_name}/"
  }

  execution_property {
    max_concurrent_runs = 1
  }

  depends_on = [terraform_data.bucket]
}

resource "aws_glue_crawler" "gold" {
  name          = "${var.project_name}-gold-crawler"
  database_name = aws_glue_catalog_database.catalogo.name
  role          = var.lab_role_arn

  s3_target {
    path = "s3://${var.bucket_name}/gold/"
  }

  schema_change_policy {
    delete_behavior = "LOG"
    update_behavior = "UPDATE_IN_DATABASE"
  }

  depends_on = [terraform_data.bucket]
}