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