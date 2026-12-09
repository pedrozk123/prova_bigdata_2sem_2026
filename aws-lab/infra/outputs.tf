output "bucket_name" {
  description = "Nome do bucket S3"
  value       = var.bucket_name
}

output "glue_job_name" {
  description = "Nome do Glue Job"
  value       = aws_glue_job.etl.name
}

output "glue_database_name" {
  description = "Nome do banco no Glue Data Catalog"
  value       = aws_glue_catalog_database.catalogo.name
}

output "glue_crawler_name" {
  description = "Nome do crawler da camada gold"
  value       = aws_glue_crawler.gold.name
}

output "athena_results_path" {
  description = "Diretorio dos resultados do Athena"
  value       = "s3://${var.bucket_name}/athena-results/"
}