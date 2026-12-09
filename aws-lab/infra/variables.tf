variable "bucket_name" {
  description = "Nome globalmente unico do bucket S3"
  type        = string
}

variable "lab_role_arn" {
  description = "ARN da LabRole do AWS Academy"
  type        = string
}

variable "project_name" {
  description = "Nome do projeto"
  type        = string
  default     = "mercadofacil"
}

variable "worker_type" {
  description = "Tipo de worker do Glue"
  type        = string
  default     = "G.1X"
}

variable "number_of_workers" {
  description = "Quantidade de workers do Glue"
  type        = number
  default     = 2
}