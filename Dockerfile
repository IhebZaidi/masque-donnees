FROM python:3.13-slim

WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY src ./src
RUN pip install --no-cache-dir .

# Le dossier de l'utilisateur est monté ici.
WORKDIR /data
USER 1000:1000

ENTRYPOINT ["masque-donnees"]
CMD ["--help"]
