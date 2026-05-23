resource "yandex_storage_bucket" "this" {
  bucket     = var.bucket_name
  force_destroy = false
  access_key = var.access_key
  secret_key = var.secret_key

  versioning {
    enabled = true
  }

  lifecycle_rule {
    id      = "expire-raw-after-180d"
    enabled = true

    prefix = "bronze/"

    expiration {
      days = 180
    }
  }

  tags = {
    environment = var.environment
    project     = "digital-clinic-data-platform"
  }
}
