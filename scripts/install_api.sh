#!/bin/bash

set -e

sudo dnf update -y

sudo dnf install -y docker git

sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" \
-o /usr/local/bin/docker-compose

sudo chmod +x /usr/local/bin/docker-compose

sudo systemctl enable docker
sudo systemctl start docker

sudo usermod -aG docker ec2-user

# Clonar repositorio solo si no existe
if [ ! -d "/home/ec2-user/app" ]; then
  git clone https://github.com/Nicolasgm13/CloudBakeryPlatform.git /home/ec2-user/app
fi

sudo chown -R ec2-user:ec2-user /home/ec2-user/app

# Eliminar contenedor viejo si existe
sudo docker rm -f reposteria-api || true

# Construir imagen Docker
sudo docker build --no-cache \
-t reposteria-api \
-f /home/ec2-user/app/api/Dockerfile \
/home/ec2-user/app

# Esperar a MongoDB y RabbitMQ
sleep 30

# Ejecutar API
sudo docker run -d \
--restart=always \
--name reposteria-api \
-p 80:8000 \
-e MONGO_URL="mongodb://admin:password123@${mongodb_ip}:27017/reposteria?authSource=admin" \
-e RABBITMQ_HOST="${rabbitmq_ip}" \
-e RABBITMQ_USER="admin" \
-e RABBITMQ_PASSWORD="password123" \
reposteria-api