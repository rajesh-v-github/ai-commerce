import { parseEnv } from "@neon/env";
import config from "./neon";

export default async function hello(): Promise<Response> {
  let databaseConfigured = false;
  try {
    const { postgres } = parseEnv(config, ["DATABASE_URL"]);
    databaseConfigured = Boolean(postgres.databaseUrl);
  } catch {
    databaseConfigured = false;
  }

  return Response.json({
    service: "SoranoGear AI Commerce — Neon Edge Health",
    project: "super-boat-75697294",
    branch: "production",
    databaseConfigured,
    status: "ok",
  });
}
