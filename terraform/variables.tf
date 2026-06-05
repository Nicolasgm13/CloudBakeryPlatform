# Variables de infraestructura AWS

variable "vpc_id" {
  default = "vpc-0ca9dd197b9269200"
}

variable "subnet_id" {
  default = "subnet-0db839b6d57cdc5d2"
}

variable "subnet_id_2" {
  default = "subnet-0d84e859eb16d92b9"
}

variable "ami_id" {
  default = "ami-02dfbd4ff395f2a1b"
}

variable "key_name" {
  default = "nicogm13"
}

variable "instance_type" {
  default = "t3.micro"
}