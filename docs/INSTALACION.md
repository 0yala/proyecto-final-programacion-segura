# Instalación paso a paso

Esta guía deja la plataforma funcionando en tu equipo. El procedimiento termina igual en Windows y en Linux: con `vagrant up` dentro de la carpeta del repositorio.

## Antes de empezar

Revisa que tu equipo cumpla con esto:

| Requisito | Mínimo |
|---|---|
| Memoria RAM | 8 GB |
| Espacio libre | 10 GB |
| Procesador | 64 bits con virtualización (Intel VT-x o AMD-V) activada en la BIOS |

## Windows 10 y 11

### 1. Comprueba la virtualización

Abre el Administrador de tareas, entra a Rendimiento y elige CPU. Abajo a la derecha debe decir «Virtualización: Habilitado». Si dice «Deshabilitado», actívala en la BIOS de tu equipo (la opción suele llamarse Intel Virtualization Technology o SVM Mode).

### 2. Instala VirtualBox

Descarga VirtualBox 7.1 o 7.2 para Windows desde https://www.virtualbox.org/wiki/Downloads e instálalo con las opciones por defecto.

### 3. Instala Vagrant

Descarga Vagrant 2.4.9 o más reciente desde https://developer.hashicorp.com/vagrant/install (versión AMD64 para Windows). Al terminar, reinicia el equipo.

Comprueba la instalación en PowerShell:

```powershell
vagrant --version
```

### 4. Clona el repositorio

Con GitHub Desktop: File, Clone repository, y elige `0yala/proyecto-final-programacion-segura`.

### 5. Levanta la plataforma

En GitHub Desktop entra a Repository y elige «Open in Command Prompt» (o abre PowerShell en la carpeta del repositorio). Luego:

```powershell
vagrant up
```

Si Windows pregunta por permisos de red para VirtualBox, acéptalos.

### Si `vagrant up` falla en Windows

Lo más común es que Hyper-V esté ocupando la virtualización. Pasa si usas WSL2, Docker Desktop o la Plataforma de máquina virtual. Los síntomas son una VM muy lenta, un ícono de tortuga en VirtualBox o errores que mencionan `VERR_VMX` o `Hyper-V`.

Para desactivarlo, abre PowerShell como administrador, ejecuta lo siguiente y reinicia:

```powershell
bcdedit /set hypervisorlaunchtype off
```

Para volver a usar WSL2 o Docker Desktop más adelante:

```powershell
bcdedit /set hypervisorlaunchtype auto
```

Si el error continúa, entra a Seguridad de Windows, Seguridad del dispositivo, Aislamiento del núcleo, y desactiva «Integridad de memoria». Después reinicia.

## Linux (Debian, Ubuntu y derivados)

### 1. Instala VirtualBox

Descarga el paquete `.deb` de tu distribución desde https://www.virtualbox.org/wiki/Linux_Downloads e instálalo:

```bash
sudo apt install ./virtualbox-7.2_*.deb
sudo usermod -aG vboxusers "$USER"
```

Cierra sesión y vuelve a entrar para que el grupo `vboxusers` tenga efecto.

### 2. Instala Vagrant

El paquete `vagrant` de los repositorios de Debian y Ubuntu suele estar desactualizado. Usa el repositorio de HashiCorp:

```bash
wget -O - https://apt.releases.hashicorp.com/gpg | sudo gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg
echo "deb [signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/hashicorp.list
sudo apt update && sudo apt install vagrant
vagrant --version
```

En Linux Mint cambia `$(lsb_release -cs)` por el nombre de la versión de Ubuntu en la que se basa (por ejemplo `noble`). Para otras distribuciones sigue https://developer.hashicorp.com/vagrant/install.

### 3. Clona y levanta

```bash
git clone https://github.com/0yala/proyecto-final-programacion-segura.git
cd proyecto-final-programacion-segura
vagrant up
```

### Si `vagrant up` falla en Linux

Si aparece `VERR_VMX_IN_VMX_ROOT_MODE` o un mensaje sobre KVM, el módulo KVM del kernel está ocupando la virtualización. Descárgalo mientras usas VirtualBox:

```bash
sudo modprobe -r kvm_intel kvm   # en procesadores AMD: kvm_amd kvm
```

## Comprobar que funciona

1. Abre https://localhost:8443 en el navegador.
2. Acepta la advertencia del certificado autofirmado. Aparece porque el certificado se genera en tu propia VM y no lo firma una autoridad pública.
3. Debe aparecer la página de inicio de la plataforma.

Para una revisión completa:

```bash
vagrant ssh -c "cd /vagrant && ./scripts/estado.sh"
```

Todas las líneas deben decir `[OK]`. El resultado queda en `evidencias/estado.txt`.

## Problemas comunes

| Síntoma | Causa | Solución |
|---|---|---|
| `bash\r: No such file or directory` | Los scripts tienen finales de línea de Windows | Revisa que exista `.gitattributes`, borra la carpeta del repo y vuelve a clonar |
| `The forwarded port to 8443 is already in use` | Otro programa usa el puerto 8443 | En PowerShell `$env:VM_PUERTO=9443; vagrant up`; en Linux `VM_PUERTO=9443 vagrant up` |
| La VM no arranca por falta de memoria | Tu equipo tiene poca RAM libre | Usa 3 GB: `$env:VM_MEMORIA=3072` (Windows) o `VM_MEMORIA=3072` (Linux) antes de `vagrant up` |
| `Vagrant has detected that you have a version of VirtualBox installed that is not supported` | Vagrant es más viejo que VirtualBox | Actualiza Vagrant a 2.4.9 o más reciente |
| La carpeta `/vagrant` está vacía dentro de la VM | Las Guest Additions no cargaron | `vagrant reload` |
| `https://localhost:8443` no responde | Algún servicio no arrancó | `vagrant ssh -c "cd /vagrant && ./scripts/estado.sh"` y luego `./scripts/logs.sh <servicio>` |
| Cambié el código y no veo el cambio | La imagen no se reconstruyó | Dentro de la VM: `cd /vagrant && ./scripts/levantar.sh` |

## Qué hace `vagrant up` por dentro

1. Descarga la imagen `bento/debian-12` (solo la primera vez).
2. Crea la VM con 4 GB de RAM y 2 núcleos, y comparte la carpeta del repositorio en `/vagrant`.
3. Instala Docker Engine desde su repositorio oficial (`infra/vagrant/provision.sh`).
4. Crea el archivo `.env` con contraseñas aleatorias y un certificado TLS para `localhost` (`infra/vagrant/arranque.sh`).
5. Construye las imágenes y levanta los contenedores con `docker compose`.

El archivo `.env` se crea una sola vez y está en `.gitignore`. Si lo borras, `vagrant provision` genera uno nuevo con contraseñas distintas. En ese caso también hay que reiniciar la base de datos con `./scripts/reiniciar_datos.sh`, porque PostgreSQL conserva las contraseñas anteriores.
