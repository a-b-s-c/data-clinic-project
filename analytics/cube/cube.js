module.exports = {
  apiSecret: process.env.CUBEJS_API_SECRET || "dev-secret",
  dbType: process.env.CUBEJS_DB_TYPE || "clickhouse"
};
