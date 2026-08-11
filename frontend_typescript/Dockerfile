ARG NODE_VERSION=12
FROM node:${NODE_VERSION}-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install --ignore-scripts
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm","start"]
