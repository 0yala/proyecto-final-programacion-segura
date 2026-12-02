# -*- mode: ruby -*-
# vi: set ft=ruby :
#
# Máquina virtual de la Plataforma de Auditoría STRIDE.
# Funciona igual en Windows y en Linux con VirtualBox.
#
# Uso:
#   vagrant up        crea la VM, instala Docker y levanta la plataforma
#   vagrant ssh       entra a la VM
#   vagrant halt      apaga la VM
#   vagrant destroy   borra la VM (los datos de la base se pierden)
#
# Variables opcionales (se definen antes de "vagrant up"):
#   VM_MEMORIA   memoria en MB (por defecto 4096)
#   VM_CPUS      núcleos (por defecto 2)
#   VM_PUERTO    puerto HTTPS en tu equipo (por defecto 8443)

Vagrant.require_version ">= 2.4.9"

MEMORIA = ENV.fetch("VM_MEMORIA", "4096").to_i
CPUS    = ENV.fetch("VM_CPUS", "2").to_i
PUERTO  = ENV.fetch("VM_PUERTO", "8443").to_i

Vagrant.configure("2") do |config|
  # Debian 12 con las Guest Additions de VirtualBox ya instaladas.
  # Sin ellas la carpeta compartida /vagrant no funciona en Windows.
  config.vm.box = "bento/debian-12"
  config.vm.hostname = "auditoria-stride"

  # Solo se publica el puerto HTTPS y solo en 127.0.0.1,
  # así la plataforma no queda expuesta a la red local.
  config.vm.network "forwarded_port", guest: 443, host: PUERTO,
    host_ip: "127.0.0.1", id: "https"

  # El repositorio queda disponible dentro de la VM en /vagrant.
  config.vm.synced_folder ".", "/vagrant"

  config.vm.provider "virtualbox" do |vb|
    vb.name   = "auditoria-stride"
    vb.memory = MEMORIA
    vb.cpus   = CPUS
  end

  # 1. Se ejecuta solo la primera vez: instala Docker y lo configura.
  config.vm.provision "base", type: "shell",
    path: "infra/vagrant/provision.sh"

  # 2. Se ejecuta en cada "vagrant up": genera secretos y certificados
  #    si faltan, construye las imágenes y levanta los contenedores.
  config.vm.provision "arranque", type: "shell", run: "always",
    path: "infra/vagrant/arranque.sh", env: { "VM_PUERTO" => PUERTO.to_s }
end
