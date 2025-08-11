
docker save -o mysql-docker-local.tar mysql:latest
docker load -i mysql-docker-local.tar



docker save -o rabbitmq-docker-local.tar rabbitmq:management
docker load -i rabbitmq-docker-local.tar