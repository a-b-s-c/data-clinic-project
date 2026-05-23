output "bucket_name" {
  value = module.object_storage.bucket_name
}

output "kafka_cluster_id" {
  value = module.kafka.cluster_id
}

output "vm_public_ip" {
  value = module.vm.external_ip
}
