# Installing PowerDNS-Admin on Ubuntu or Debian based systems

First setup your database accordingly:
[Database Setup](../database-setup/README.md)

## Install required packages

### Install required packages for building Python libraries (`Python max 3.10`)

For Debian 11 (Bullseye) and Ubuntu 22.04 (Jammy):

```bash
sudo apt-get update
sudo apt-get install -y python3-dev git libsasl2-dev libldap2-dev python3-venv libmariadb-dev pkg-config build-essential curl libpq-dev
```

Older systems might also need the following:

```bash
sudo apt-get install -y libssl-dev libxml2-dev libxslt1-dev libxmlsec1-dev libffi-dev apt-transport-https virtualenv
```

> **Note:** This release targets **Python max 3.10** (`3.10` default on Ubuntu 22.04 and `alpine:3.17`; ensure Python `3.10` is active when creating `venv`).

### Install Node.js 22 LTS

```bash
curl -sL https://deb.nodesource.com/setup_22.x | sudo bash -
sudo apt-get install -y nodejs
```

### Install yarn to build asset files

For Debian 11 (Bullseye) and Ubuntu 22.04 (Jammy):

```bash
curl -sL https://dl.yarnpkg.com/debian/pubkey.gpg | gpg --dearmor | sudo tee /usr/share/keyrings/yarnkey.gpg >/dev/null
echo "deb [signed-by=/usr/share/keyrings/yarnkey.gpg] https://dl.yarnpkg.com/debian stable main" | sudo tee /etc/apt/sources.list.d/yarn.list
sudo apt-get update && sudo apt-get install -y yarn
```

### Checkout source code and create virtualenv

_**Note:**_ Please adjust `/opt/web/powerdns-admin` to your local web application directory.

```bash
git clone https://github.com/alsyundawy/PowerDNS-Admin.git /opt/web/powerdns-admin
cd /opt/web/powerdns-admin
python3.10 -m venv ./venv
```

Activate your Python 3.10 environment and install libraries:

```bash
source ./venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## Running PowerDNS-Admin

Create a PowerDNS-Admin config file and adjust it for your environment. Change `SECRET_KEY` to a long random string that you generated yourself ([see Flask docs](https://flask.palletsprojects.com/en/2.2.x/config/#SECRET_KEY)):

```bash
cp /opt/web/powerdns-admin/configs/development.py /opt/web/powerdns-admin/configs/production.py
vim /opt/web/powerdns-admin/configs/production.py
export FLASK_CONF=../configs/production.py
```

Run the DB migration:

```bash
export FLASK_APP=powerdnsadmin/__init__.py
flask db upgrade
```

Generate frontend asset files:

```bash
yarn install --pure-lockfile
flask assets build
```

Run PowerDNS-Admin for development verification:

```bash
./run.py
```

For production deployments, use Gunicorn or uWSGI behind Nginx or Apache. See [Running PowerDNS-Admin with Systemd, Gunicorn and Nginx](../web-server/Running-PowerDNS-Admin-with-Systemd-Gunicorn-and-Nginx.md) for instructions.

From here you can follow the [Getting started guide](../configuration/Getting-started.md).
