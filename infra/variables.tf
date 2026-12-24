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