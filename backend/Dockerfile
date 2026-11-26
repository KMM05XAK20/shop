FROM python:3.12-slim

# Сертификаты НУЦ Минцифры: шлюз Сбера может отдавать TLS на них.
# Проверь, что ссылки живые, перед сборкой.
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl \
 && curl -fsSL https://gu-st.ru/content/lending/russian_trusted_root_ca_pem.crt \
      -o /usr/local/share/ca-certificates/russian_trusted_root_ca.crt \
 && curl -fsSL https://gu-st.ru/content/lending/russian_trusted_sub_ca_pem.crt \
      -o /usr/local/share/ca-certificates/russian_trusted_sub_ca.crt \
 && update-ca-certificates \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .