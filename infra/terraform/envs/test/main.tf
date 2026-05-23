terraform {
  required_version = ">= 1.6.0"

  required_providers {
    yandex = {
      source  = "yandex-cloud/yandex"
      version = "~> 0.136"
    }
  }

  backend "s3" {
    endpoint                    = "storage.yandexcloud.net"
    region                      = "ru-central1"
    skip_region_validation      = true
    skip_credentials_validation = true
    skip_requesting_account_id  = true
    use_path_style              = true
    key                         = "terraform/test.tfstate"
  }
}

provider "yandex" {
  cloud_id  = var.cloud_id
  folder_id = var.folder_id
  zone      = var.zone
  token     = var.yc_token
}

module "network" {
  source       = "../../modules/network"
  network_name = "udp-test-network"
  subnet_name  = "udp-test-subnet"
  zone         = var.zone
  subnet_cidr  = "10.20.0.0/24"
}

module "object_storage" {
  source      = "../../modules/object_storage"
  bucket_name = var.data_lake_bucket
  environment = "test"
  access_key  = var.s3_access_key
  secret_key  = var.s3_secret_key
}

module "kafka" {
  source             = "../../modules/kafka"
  cluster_name       = "udp-test-kafka"
  network_id         = module.network.network_id
  zone               = var.zone
  brokers_count      = 1
  resource_preset_id = "s2.micro"
}

module "vm" {
  source         = "../../modules/vm"
  instance_name  = "udp-test-orchestrator"
  zone           = var.zone
  subnet_id      = module.network.subnet_id
  image_id       = var.vm_image_id
  cloud_init_path = "${path.module}/cloud-init.yaml"
}
