variable "cluster_name" {
  type = string
}

variable "network_id" {
  type = string
}

variable "zone" {
  type = string
}

variable "brokers_count" {
  type    = number
  default = 1
}

variable "resource_preset_id" {
  type    = string
  default = "s2.micro"
}

variable "disk_size_gb" {
  type    = number
  default = 20
}
