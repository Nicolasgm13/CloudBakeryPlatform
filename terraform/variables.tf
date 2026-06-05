# Definimos las variables para no hardcodear todo si es posible
variable "vpc_id" {
  default = "vpc-02444382d5e76348c"
}

variable "subnet_id" {
  default = "subnet-04d18c174356461c7"
}

variable "subnet_id_2" {
  default = "subnet-006dc4e2f69022b79"
}

variable "ami_id" {
  default = "ami-02dfbd4ff395f2a1b" # Amazon Linux 2023
}

variable "key_name" {
  default = "vockey"
}

variable "instance_type" {
  default = "t3.micro"
}
