# Decisions

## Hosting

- The frontend is a static Next.js export on GitHub Pages at `https://nobuddy.org/FairBuddy`, like the other nobuddy projects.
- The base path comes from the Pages site URL at deploy time, so a custom domain needs no code change.
- The API runs on API Gateway's own URL, so it is a separate origin from the site. It allows CORS from `https://nobuddy.org` (plus `http://localhost:3000` on dev stacks).
- All Pages sites of the org share the `nobuddy.org` origin. Tokens are therefore kept in memory, not in `localStorage`.

## Data model

- One DynamoDB table with generic keys `pk`/`sk` and one index `gsi1` (`gsi1pk`/`gsi1sk`) for inverted lookups.

    | Item       | `pk`         | `sk`            | `gsi1pk`      | `gsi1sk`     |
    | ---------- | ------------ | --------------- | ------------- | ------------ |
    | Group      | `GROUP#<id>` | `META`          |               |              |
    | Membership | `GROUP#<id>` | `MEMBER#<user>` | `USER#<user>` | `GROUP#<id>` |
    | Expense    | `GROUP#<id>` | `EXP#<ulid>`    |               |              |

- IDs are ULIDs, so expenses sort by time.

- Money is an integer amount in minor units plus an ISO 4217 currency code per expense. No floats.

- Splits are stored per expense and always add up to the total. Leftover cents are assigned by the largest remainder, deterministically.

- Balances are computed per currency from a group query. There is no currency conversion.

- Point-in-time recovery is always on. Deletion protection follows `fairbuddy:protect`.

## API

- API Gateway HTTP API with a Cognito JWT authorizer on `ANY /{proxy+}`.
- `OPTIONS /{proxy+}` has no authorizer, so browser preflights are not rejected. The Lambda answers them with 204, and API Gateway adds the CORS headers.
- One Lambda (Python 3.14, arm64, 512 MB, 10 s) in `services/api`, routed with Powertools. Domain logic (money, splits, balances) stays free of AWS code; data access goes through a repository.
- The Lambda gets the table name as `TABLE_NAME`. Its role allows only item operations on the table and its indexes.
- Logs are kept 14 days. The stage throttles at 10 requests per second (burst 20).

## Identity

- Cognito user pool with email sign-in and self sign-up.
- Public web client without a secret: authorization code flow with PKCE, classic hosted UI. Managed login would need a branding style per app client first.
- The Cognito `sub` is the user ID. With `fairbuddy:protect` the pool has deletion protection, because a new pool means new IDs.

## Environments

- Separate AWS accounts for dev and prod, one Pulumi stack each, KMS secrets provider, OIDC deploy roles.
- Until those accounts exist, everything runs as the `dev` stack in the current account.
- Stack config: `fairbuddy:protect` (prod: `true`) turns on deletion protection and drops the localhost origin and callbacks.
- The scripts act on `$STACK` (default `dev`). The region is `eu-central-1`, pinned in the stack config.
- The `Stack` workflow deploys or destroys the `dev` stack on GitHub. It is started by hand and shows the outputs in its summary. After a deploy that creates the stack anew, the repository variables below need the new outputs.
- The Pages build reads the repository variables `API_URL`, `LOGIN_URL` and `USER_POOL_CLIENT_ID` (stack outputs, not secrets), for example `gh variable set API_URL --body "$(pulumi stack output api_url)"`.

## Lambda packaging

- `./buddy.sh service package` builds `build/lambda/api` with `uv export --no-editable` and `uv pip install --target`.
- `./buddy.sh pulumi deploy` packages first.
