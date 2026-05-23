FROM node:20-alpine
WORKDIR /cube
COPY analytics/cube/package.json /cube/package.json
RUN npm install
COPY analytics/cube /cube
EXPOSE 4000
CMD ["npm", "run", "dev"]
