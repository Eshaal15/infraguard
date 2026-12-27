terraform {
  required_version = ">= 1.5.0"

  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {
  # Windows with Docker Desktop. On Linux or macOS this would be unix:///var/run/docker.sock
  host = "npipe:////.//pipe//docker_engine"
}

resource "docker_network" "infraguard" {
  name = "infraguard-tf"
}

resource "docker_volume" "db_data" {
  name = "infraguard-tf-db-data"
}

resource "docker_image" "postgres" {
  name         = "postgres:${var.postgres_image_tag}"
  keep_locally = true
}

resource "docker_container" "db" {
  name    = "infraguard-tf-db"
  image   = docker_image.postgres.image_id
  restart = "unless-stopped"
  wait    = true

  env = [
    "POSTGRES_USER=${var.postgres_user}",
    "POSTGRES_PASSWORD=${var.postgres_password}",
    "POSTGRES_DB=${var.postgres_db}",
  ]

  networks_advanced {
    name    = docker_network.infraguard.name
    aliases = ["db"]
  }

  volumes {
    volume_name    = docker_volume.db_data.name
    container_path = "/var/lib/postgresql/data"
  }

  healthcheck {
    test         = ["CMD-SHELL", "pg_isready -h 127.0.0.1 -U ${var.postgres_user} -d ${var.postgres_db}"]
    interval     = "5s"
    timeout      = "5s"
    retries      = 10
    start_period = "10s"
  }
}

resource "docker_image" "quotes_api" {
  name = "infraguard-tf-quotes-api:latest"

  build {
    context = "${path.module}/../quotes-api"
  }

  triggers = {
    src_hash = sha1(join("", [
      for f in fileset("${path.module}/../quotes-api", "*") :
      filesha1("${path.module}/../quotes-api/${f}")
    ]))
  }
}

resource "docker_image" "web" {
  name = "infraguard-tf-web:latest"

  build {
    context = "${path.module}/../web"
  }

  triggers = {
    src_hash = sha1(join("", [
      for f in setunion(
        fileset("${path.module}/../web", "*"),
        fileset("${path.module}/../web", "templates/*")
      ) :
      filesha1("${path.module}/../web/${f}")
    ]))
  }
}

resource "docker_container" "quotes_api" {
  name    = "infraguard-tf-quotes-api"
  image   = docker_image.quotes_api.image_id
  restart = "unless-stopped"
  wait    = true

  env = [
    "DB_HOST=db",
    "POSTGRES_USER=${var.postgres_user}",
    "POSTGRES_PASSWORD=${var.postgres_password}",
    "POSTGRES_DB=${var.postgres_db}",
  ]

  networks_advanced {
    name    = docker_network.infraguard.name
    aliases = ["quotes-api"]
  }

  healthcheck {
    test         = ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')"]
    interval     = "5s"
    timeout      = "5s"
    retries      = 10
    start_period = "10s"
  }

  depends_on = [docker_container.db]
}

resource "docker_container" "web" {
  name    = "infraguard-tf-web"
  image   = docker_image.web.image_id
  restart = "unless-stopped"
  wait    = true

  env = [
    "QUOTES_URL=http://quotes-api:5000/quote",
  ]

  networks_advanced {
    name    = docker_network.infraguard.name
    aliases = ["web"]
  }

  healthcheck {
    test         = ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"]
    interval     = "5s"
    timeout      = "5s"
    retries      = 10
    start_period = "10s"
  }

  depends_on = [docker_container.quotes_api]
}

resource "docker_image" "nginx" {
  name         = "nginx:${var.nginx_image_tag}"
  keep_locally = true
}

resource "docker_container" "nginx" {
  name    = "infraguard-tf-nginx"
  image   = docker_image.nginx.image_id
  restart = "unless-stopped"

  ports {
    internal = 80
    external = var.external_port
  }

  upload {
    file    = "/etc/nginx/nginx.conf"
    content = file("${path.module}/../nginx/nginx.conf")
  }

  networks_advanced {
    name = docker_network.infraguard.name
  }

  depends_on = [
    docker_container.web,
    docker_container.quotes_api,
  ]
}