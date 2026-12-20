import { check } from "k6";
import http from "k6/http";

const API_URL = (__ENV.API_URL ?? "").replace(/\/$/, "");
const ORIGIN = __ENV.ORIGIN ?? "https://nobuddy.org";

export const options = {
  scenarios: {
    api: {
      executor: "ramping-arrival-rate",
      startRate: 1,
      timeUnit: "1s",
      preAllocatedVUs: 10,
      maxVUs: 50,
      stages: [
        { target: 10, duration: "30s" },
        { target: 10, duration: "1m" },
        { target: 0, duration: "15s" },
      ],
    },
  },
  thresholds: {
    checks: ["rate>0.99"],
    http_reqs: ["count>0"],
    http_req_duration: ["p(95)<500"],
  },
};

export default function api() {
  const url = `${API_URL}/groups`;

  const preflight = http.options(url, null, {
    headers: {
      Origin: ORIGIN,
      "Access-Control-Request-Method": "GET",
      "Access-Control-Request-Headers": "authorization",
    },
  });
  check(preflight, {
    "preflight allows the site origin": (response) =>
      [200, 204].includes(response.status) &&
      response.headers["Access-Control-Allow-Origin"] === ORIGIN,
  });

  const anonymous = http.get(url, {
    headers: { Origin: ORIGIN },
    responseCallback: http.expectedStatuses(401),
  });
  check(anonymous, {
    "unauthenticated requests are rejected": (response) =>
      response.status === 401,
  });
}
