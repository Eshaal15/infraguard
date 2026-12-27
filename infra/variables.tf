variable "postgres_user" {
  type    = string
  default = "quotes_user"
}

variable "postgres_db" {
  type    = string
  default = "quotes"
}

variable "postgres_password" {
  type      = string
  sensitive = true
}

variable "external_port" {
  type    = number
  default = 8080
}

variable "nginx_image_tag" {
  type    = string
  default = "1.27-alpine"
}

variable "postgres_image_tag" {
  type    = string
  default = "16"
}