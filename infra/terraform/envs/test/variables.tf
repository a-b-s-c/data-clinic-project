variable "cloud_id" { type = string }
variable "folder_id" { type = string }
variable "yc_token" { type = string, sensitive = true }
variable "zone" { type = string, default = "ru-central1-a" }
variable "data_lake_bucket" { type = string }
variable "s3_access_key" { type = string, sensitive = true }
variable "s3_secret_key" { type = string, sensitive = true }
variable "vm_image_id" { type = string }
