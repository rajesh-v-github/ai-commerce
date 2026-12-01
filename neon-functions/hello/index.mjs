export default async function hello() {
  const databaseConfigured = Boolean(
    typeof process !== "undefined" && process.env && process.env.DATABASE_URL
  );

  return Response.json({
    service: "SoranoGear AI Commerce — Neon Edge Health",
    project: "super-boat-75697294",
    branch: "production",
    databaseConfigured,
    status: "ok",
  });
}
