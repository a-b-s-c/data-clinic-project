resource "yandex_mdb_kafka_cluster" "this" {
  name        = var.cluster_name
  environment = "PRESTABLE"
  network_id  = var.network_id

  config {
    assign_public_ip = true

    brokers_count = var.brokers_count
    zones         = [var.zone]

    kafka {
      version = "3.5"
    }
  }

  resources {
    resource_preset_id = var.resource_preset_id
    disk_type_id       = "network-ssd"
    disk_size          = var.disk_size_gb
  }
}

resource "yandex_mdb_kafka_topic" "imaging_events" {
  cluster_id         = yandex_mdb_kafka_cluster.this.id
  name               = "imaging_events"
  partitions         = 3
  replication_factor = 1
}

resource "yandex_mdb_kafka_topic" "patient_events" {
  cluster_id         = yandex_mdb_kafka_cluster.this.id
  name               = "patient_events"
  partitions         = 3
  replication_factor = 1
}
