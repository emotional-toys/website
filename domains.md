# Companion domains

This is the public-name and redirect inventory for the Supertoys companion constellation. It documents defensive aliases; Cloudflare Redirect Rules must enforce them before traffic reaches an origin.

## Canonical sites

| Companion | Canonical domain |
| --- | --- |
| Rhoda the Fox | `rhoda-fox.com` |
| Henry the Bear | `henry-bear.com` |
| Letty Fawn | `letty-fawn.com` |
| Dot Pavie | `dot-pavie.com` |

## Defensive redirect rules

Configure permanent redirects at Cloudflare, preserving the request path and query string.

| Registered alias | Redirect target | Status |
| --- | --- | --- |
| `rhodafox.com` | `https://rhoda-fox.com/$1` | redirect-only defensive alias |
| `lettyfawn.com` | `https://letty-fawn.com/$1` | redirect-only defensive alias |
| `dotpavie.com` | `https://dot-pavie.com/$1` | redirect-only defensive alias |

`henrybear.com` is already held by another registrant. It is not part of this redirect set and must not be presented as an official Henry domain.

## Cloudflare rule shape

For each alias: match hostname exactly, issue a permanent redirect (301 or 308) to the canonical host, and preserve both path and query string. Keep the alias DNS proxied through Cloudflare so the redirect rule runs at the edge; no origin hosting is required for an alias domain.
