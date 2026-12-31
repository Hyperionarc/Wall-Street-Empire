# Wall Street Empire : un seul service qui sert le jeu (city.html) ET le serveur de salle multijoueur (WebSocket /ws).
# Construction (depuis le dossier wall-street-empire/) : docker build -t wse-salle .   puis : docker run -p 8080:8080 wse-salle
# city.pub.html (version allégée, tools/build_pub.sh) est servie à la place de city.html si elle est présente. Aucun secret.
FROM node:22-alpine
WORKDIR /app
COPY server/package.json server/package-lock.json server/
RUN npm ci --prefix server --omit=dev --no-audit --no-fund
COPY server/server.js server/
COPY city*.html ./
# Images du rendu amélioré (liste blanche côté serveur : server.js, ASSET_RE) ; ~15 Mo. Les sprites de ville vivante (assets/humains_v2, 47 Mo) ne sont pas copiés.
COPY assets/terrain_aaa assets/terrain_aaa/
COPY assets/terrain_aaa_v2 assets/terrain_aaa_v2/
COPY assets/batiments_aaa assets/batiments_aaa/
COPY assets/interieurs_aaa assets/interieurs_aaa/
COPY assets/batiments_flux assets/batiments_flux/
COPY assets/chantier_naval_v2 assets/chantier_naval_v2/
COPY assets/mall_v3 assets/mall_v3/
ENV NODE_ENV=production PORT=8080
EXPOSE 8080
USER node
CMD ["node", "server/server.js"]
