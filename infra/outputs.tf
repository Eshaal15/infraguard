output "app_url" {
  description = "Open this in your browser"
  value       = "http://localhost:${var.external_port}"
}

output "api_url" {
  description = "Quote API through the gateway"
  value       = "http://localhost:${var.external_port}/api/quote"
}