# PipFeed Article Extractor for Dify

Give it an article URL. Get back named workflow variables you can use in the next node, with no parsing step.

| Variable | What it holds |
| --- | --- |
| `title` | Article title |
| `author` | Author |
| `date` | Publication date |
| `site_name` | Site name |
| `image` | Main image address |
| `description` | Page description |
| `article_text` | Clean article text |
| `article_markdown` | Article as Markdown |
| `summary` | Sentences picked from the article (not written by AI) |
| `url` | The address that was read |

`author`, `date` and the other fields are empty when PipFeed does not find them. The tool also returns the standard `text` (Markdown) and `json` outputs.

## Set up

1. Open [PipFeed on api.market](https://api.market/store/pipfeed/parse) and start a plan.
2. Copy your key from the account menu, **API Keys**. A RapidAPI key does not work with this plugin.
3. In Dify, install the plugin, open it and choose **Authorize**, then paste the key.

Saving the key reads one article, which uses one call.

Free trial: 500 calls, once, for 7 days, no card. Paid plans start at $4.99 a month for 5,000 calls. The listing page has the current plans.

## Use

Add **Extract Article** to a workflow or chatflow and set **Article URL** to a variable or a link. It also works as an agent tool.

To keep a workflow running past a link that cannot be read, set the node's error handling to a default value or a fail branch.

## Connection requirements

The plugin runtime needs outbound HTTPS to `prod.api.market`.

## What it cannot read

It reads public articles whose text is in the page. It does not get past logins, paywalls or bot checks. A cookie wall or bot check can sometimes come back as text, so check `article_text` when it matters.

## Source and support

Source: https://github.com/induciveai/dify-plugin-pipfeed. Report a problem in [issues](https://github.com/induciveai/dify-plugin-pipfeed/issues) or write to pluck@inducive.ai.

Built and maintained for PipFeed by Inducive AI. The code is written by AI agents and reviewed by another agent. MIT licence.
