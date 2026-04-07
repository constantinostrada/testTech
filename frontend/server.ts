/**
 * Custom Express server for the Next.js application.
 *
 * Wraps Next.js with an Express layer so that cross-cutting middleware
 * (e.g. rate limiting) can be applied globally before any route is handled.
 *
 * Usage:
 *   Development  → next dev  (uses Next.js built-in server; see README)
 *   Production   → npm run build && npm start
 */

import { createServer } from "node:http";
import { parse } from "node:url";

import express from "express";
import next from "next";

import { globalRateLimiter } from "./lib/middleware/rate-limiter";

const dev = process.env.NODE_ENV !== "production";
const hostname = process.env.HOSTNAME ?? "0.0.0.0";
const port = parseInt(process.env.PORT ?? "3000", 10);

const app = next({ dev, hostname, port });
const handle = app.getRequestHandler();

app.prepare().then(() => {
  const server = express();

  // ── Global middleware ────────────────────────────────────────────────
  // Rate limiting is applied to every incoming request before Next.js
  // processes it, covering all pages, API routes, and static assets.
  server.use(globalRateLimiter);

  // ── Delegate all requests to Next.js ────────────────────────────────
  server.all("*", (req, res) => {
    const parsedUrl = parse(req.url ?? "/", true);
    handle(req, res, parsedUrl);
  });

  // ── Start listening ──────────────────────────────────────────────────
  createServer(server).listen(port, hostname, () => {
    console.log(
      `> Server ready on http://${hostname}:${port} [${dev ? "development" : "production"}]`
    );
  });
});
